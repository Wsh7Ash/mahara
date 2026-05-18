const express = require('express');
const cors = require('cors');
const Verifier = require('./Verifier');
const app = express();
app.use(cors());
app.use(express.json());

const verifier = new Verifier();
verifier.addTrustedIssuer('did:mahara:issuer');

app.post('/verify', async (req, res) => {
  const result = await verifier.verify(req.body);
  res.json(result);
});

app.get('/trusted-issuers', (req, res) => {
  res.json({ issuers: [...verifier.trustedIssuers] });
});

app.listen(5001, () => console.log('Verifier API on :5001'));
