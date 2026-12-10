from io import BytesIO
from unittest.mock import patch

from django.core.files.uploadedfile import InMemoryUploadedFile, SimpleUploadedFile
from django.core.files.uploadhandler import StopFutureHandlers, StopUpload
from django.test import Client, SimpleTestCase, override_settings
from django.urls import reverse

from request_a_govuk_domain.request.utils import AlwaysMemoryUploadHandler


@override_settings(FILE_UPLOAD_MAX_MEMORY_SIZE=4)
class AlwaysMemoryUploadHandlerTests(SimpleTestCase):
    def create_handler(self):
        handler = AlwaysMemoryUploadHandler(request=None)
        handler.handle_raw_input(BytesIO(b"data"), {}, 4, None)
        with self.assertRaises(StopFutureHandlers):
            handler.new_file(
                field_name="file",
                file_name="test.txt",
                content_type="text/plain",
                content_length=None,
                charset=None,
                content_type_extra=None,
            )
        return handler

    def test_accepts_a_file_at_the_configured_limit_in_memory(self):
        handler = self.create_handler()

        handler.receive_data_chunk(b"data", 0)
        uploaded_file = handler.file_complete(4)

        self.assertIsInstance(uploaded_file, InMemoryUploadedFile)
        self.assertEqual(b"data", uploaded_file.read())

    def test_rejects_a_file_over_the_configured_limit_without_temp_file(self):
        handler = self.create_handler()

        with patch("tempfile.NamedTemporaryFile") as temp_file:
            with self.assertRaises(StopUpload):
                handler.receive_data_chunk(b"data!", 0)

        temp_file.assert_not_called()


@override_settings(
    # Multipart framing adds bytes beyond the uploaded file itself.
    FILE_UPLOAD_MAX_MEMORY_SIZE=1024,
    IS_SCANNING_ENABLED=False,
    SESSION_ENGINE="django.contrib.sessions.backends.signed_cookies",
)
class UploadViewPostTests(SimpleTestCase):
    def setUp(self):
        self.client = Client()
        self.client.raise_request_exception = False
        session = self.client.session
        session["registration_data"] = {}
        session.save()

    @patch("request_a_govuk_domain.request.views.select_storage")
    @patch("request_a_govuk_domain.request.views.handle_uploaded_file")
    def test_post_accepts_a_file_at_the_limit(
        self,
        handle_uploaded_file,
        select_storage,
    ):
        handle_uploaded_file.return_value = "session/saved.pdf"
        select_storage.return_value.url.return_value = "https://files.test/saved.pdf"

        response = self.client.post(
            reverse("exemption_upload"),
            {"file": SimpleUploadedFile("evidence.pdf", b"data", "application/pdf")},
        )

        self.assertRedirects(response, reverse("exemption_upload_confirm"))
        uploaded_file = handle_uploaded_file.call_args.args[0]
        self.assertIsInstance(uploaded_file, InMemoryUploadedFile)
        self.assertEqual(4, uploaded_file.size)

    @patch("request_a_govuk_domain.request.views.select_storage")
    @patch("request_a_govuk_domain.request.views.handle_uploaded_file")
    def test_post_stops_when_request_exceeds_memory_limit(
        self,
        handle_uploaded_file,
        select_storage,
    ):
        handle_uploaded_file.return_value = "session/saved.pdf"
        select_storage.return_value.url.return_value = "https://files.test/saved.pdf"

        response = self.client.post(
            reverse("exemption_upload"),
            {
                "file": SimpleUploadedFile(
                    "evidence.pdf",
                    b"data" * 256,
                    "application/pdf",
                ),
            },
        )

        self.assertEqual(200, response.status_code)
        handle_uploaded_file.assert_not_called()
        select_storage.assert_not_called()
        self.assertFormError(
            response.context_data["form"],
            "file",
            "The selected file must be smaller than 10MB",
        )

    @patch("request_a_govuk_domain.request.views.select_storage")
    @patch("request_a_govuk_domain.request.views.handle_uploaded_file")
    def test_post_stops_when_request_doesnt_contain_file(
        self,
        handle_uploaded_file,
        select_storage,
    ):
        handle_uploaded_file.return_value = "session/saved.pdf"
        select_storage.return_value.url.return_value = "https://files.test/saved.pdf"

        response = self.client.post(
            reverse("exemption_upload"),
            {},
        )

        self.assertEqual(200, response.status_code)
        handle_uploaded_file.assert_not_called()
        select_storage.assert_not_called()
        self.assertFormError(
            response.context_data["form"],
            "file",
            "Select the file you want to upload",
        )
