import './base.cy'

describe('Bad domain names', () => {
  it('accepts valid domain names', () => {
    cy.goToDomainViaRoute(3)
    cy.enterDomainName('dosac')
    cy.checkPageTitleIncludes('Is dosac.gov.uk the correct domain name?')
  })

  it('accepts valid domain names with hyphens', () => {
    cy.goToDomainViaRoute(3)
    cy.enterDomainName('dos-ac')
    cy.checkPageTitleIncludes('Is dos-ac.gov.uk the correct domain name?')
  })

  it('accepts valid domain names with capitals', () => {
    cy.goToDomainViaRoute(3)
    cy.enterDomainName('DoSAC.gov.uk')
    cy.checkPageTitleIncludes('Is dosac.gov.uk the correct domain name?')
  })

  it('accepts numeric-only domain names', () => {
    cy.goToDomainViaRoute(3)
    cy.enterDomainName('2048.gov.uk')
    cy.checkPageTitleIncludes('Is 2048.gov.uk the correct domain name?')
  })

  it('accepts a name without dots and adds .gov.uk', () => {
    cy.goToDomainViaRoute(3)
    cy.enterDomainName('nodots')
    cy.checkPageTitleIncludes('Is nodots.gov.uk the correct domain name?')
  })

  it('accepts valid domain names when user has entered .gov.uk', () => {
    cy.goToDomainViaRoute(3)
    cy.enterDomainName('dosac.gov.uk')
    cy.checkPageTitleIncludes('Is dosac.gov.uk the correct domain name?')
  })

  it('rejects invalid domain names', () => {
    cy.goToDomainViaRoute(3)
    cy.enterDomainName('blahblahblahblahblahblahblahblahblahblahblahblahblahblahblahblahblahblahblahblahblahblah.gov.uk')
    cy.confirmProblem('The .gov.uk domain name must be between 3 and 63 characters')

    cy.enterDomainName('dos.ac')
    cy.confirmProblem('The .gov.uk domain name must not include any dots')

    cy.enterDomainName('dos.ac.gov.uk')
    cy.confirmProblem('The .gov.uk domain name must not include any dots');

    cy.enterDomainName('mod.gov.uk.fake.com')
    cy.confirmProblem('The .gov.uk domain name must not include any dots')

    cy.enterDomainName('mod.fake.com')
    cy.confirmProblem('The .gov.uk domain name must not include any dots')

    cy.enterDomainName('-blah.gov.uk')
    cy.confirmProblem('The .gov.uk domain name must only include lower-case letters, numbers and hyphens. The name must not start or end with a hyphen.');

    cy.enterDomainName('blah-.gov.uk')
    cy.confirmProblem('The .gov.uk domain name must only include lower-case letters, numbers and hyphens. The name must not start or end with a hyphen.');

    cy.enterDomainName('b.gov.uk')
    cy.confirmProblem('The .gov.uk domain name must be between 3 and 63 characters')
  })

  it('rejects bad domain names but accepts valid retry', () => {
    cy.goToDomainViaRoute(3)
    cy.enterDomainName('dos.ac')
    cy.confirmProblem('The .gov.uk domain name must not include any dots');
    cy.enterDomainName('dosac.gov.uk')
    cy.checkPageTitleIncludes('Is dosac.gov.uk the correct domain name?')
  })
})
