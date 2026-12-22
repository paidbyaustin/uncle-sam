# Sample demo — see the rule work without a model

```
python3 kit/verify/claim_check.py --claims examples/sample-demo/claims.jsonl --docs examples/sample-demo/docs
```

Two claims cite a quote that is on the page they name (OK). The third names a quote that is
nowhere in the document (FAIL, dropped). `survived 2 / 3; dropped 1`, exit code 1.
