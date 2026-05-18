class Verifier {
  constructor() {
    this.trustedIssuers = new Set();
  }

  addTrustedIssuer(did) {
    this.trustedIssuers.add(did);
  }

  async verify(credential) {
    if (!credential || !credential.credentialSubject) {
      return { verified: false, reason: 'Invalid credential format' };
    }
    if (!credential.proof) {
      return { verified: false, reason: 'Missing proof' };
    }
    if (!this.trustedIssuers.has(credential.issuer)) {
      return { verified: false, reason: `Untrusted issuer: ${credential.issuer}` };
    }
    if (credential.expirationDate && new Date(credential.expirationDate) < new Date()) {
      return { verified: false, reason: 'Credential expired' };
    }
    return {
      verified: true,
      subject: credential.credentialSubject.id,
      claims: credential.credentialSubject,
      issuer: credential.issuer,
      issuedAt: credential.issuanceDate
    };
  }
}

module.exports = Verifier;
