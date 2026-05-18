const express = require('express');
const cors = require('cors');
const IssuerService = require('./IssuerService');
const app = express();
app.use(cors());
app.use(express.json());

const issuer = new IssuerService();

app.post('/credentials/issue', (req, res) => {
  const { subject, claims, expirationDate } = req.body;
  const vc = issuer.issueCredential(subject, claims, expirationDate);
  res.status(201).json(vc);
});

app.post('/credentials/revoke', (req, res) => {
  const result = issuer.revokeCredential(req.body.id);
  res.json(result);
});

app.post('/credentials/verify-schema', (req, res) => {
  const valid = issuer.verifySchema(req.body);
  res.json({ valid });
});

app.listen(5000, () => console.log('Issuer API on :5000'));
