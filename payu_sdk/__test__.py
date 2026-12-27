import unittest
import payu_sdk

'# Please Note below:'
'# 1). key (i.e. gtKFFx) is testing key, you need to put your own production key before going live'
'# 2). udf1 to udf5 are optional values (i.e. you pass user defined values to these fields e.g. street name, city, address etc.'
'# 3). You should always validate hash after transaction response at your success-failure urls'
'# 4). For more info, please follow document from here : https://github.com/payu-intrepos/Documentations/wiki/Server-Side '



parameters = {"key": "gtKFFx", "txnid": "20200429103010", "productinfo": "iPhone", "firstname": "Ashish",
                      "email": "test@gmail.com", "amount": "10","udf1":"","udf2":"","udf3":"","udf4":"","udf5":""}
payment_hash = "672de0802e96766044e473db706bdb1f14dea0ad3b3a69fed02377233a8bb73c646a43520bf0d7217647945ac0f0602c49e3b4109c379df75d8dbb1d4702ae6b"
# sha512(SALT|status||||||udf5|udf4|udf3|udf2|udf1|email|firstname|productinfo|amount|txnid|key)
# as documented in PayU's server-side integration guide, with an empty status.
reverse_hash = "9bce08b9fece0787d4ba4f892b52bec1b83018f716b960a0f71b5d7e1ee55676a4ed9c4c62038c1f44a495dcda24951752dea5b1e548ee353f9b11f80761583d"
class TestPayUHashes(unittest.TestCase):

    def setUp(self):
        # The hashes below are the ones PayU's published test key/salt produce.
        # Hasher reads the credentials from the shared Base instance, so they
        # have to be set before a hash is generated.
        payu_sdk.payUClient("gtKFFx", "eCwWELxi")

    def test_generate_hash(self):

        result = payu_sdk.Hasher.generate_hash(parameters)
        self.assertEqual(result, payment_hash)
        self.assertEqual(len(parameters['key']), 6)
        self.assertIsNot(parameters['key'], "", "key should not be empty")
        self.assertIsNot(parameters['txnid'], "", "txnid should not be empty")
        self.assertIsNot(parameters['amount'], "", "amount should not be empty")
        self.assertIsNot(parameters['productinfo'], "", "productinfo should not be empty")
        self.assertLess(len(parameters['txnid']), 35, "Length of txnid is allowed to 35")
        self.assertLess(len(parameters['udf1']), 65, "Length of udf1 is allowed to 65")
        self.assertLess(len(parameters['udf2']), 65, "Length of udf2 is allowed to 65")
        self.assertLess(len(parameters['udf3']), 65, "Length of udf3 is allowed to 65")
        self.assertLess(len(parameters['udf4']), 65, "Length of udf4 is allowed to 65")
        self.assertLess(len(parameters['udf5']), 65, "Length of udf5 is allowed to 65")




    def test_validate_hash_includes_status(self):
        """The reverse hash sequence starts with the transaction status."""
        import hashlib

        params = dict(parameters, status="success")
        expected = hashlib.sha512(
            f"eCwWELxi|success||||||{params['udf5']}|{params['udf4']}|{params['udf3']}|"
            f"{params['udf2']}|{params['udf1']}|{params['email']}|{params['firstname']}|"
            f"{params['productinfo']}|{params['amount']}|{params['txnid']}|{params['key']}".encode()
        ).hexdigest()
        self.assertEqual(payu_sdk.Hasher.validate_hash(params), expected)

    def test_generate_hash_with_additional_charges(self):
        """The charge amount leads the payment sequence, not a flag."""
        import hashlib

        params = dict(parameters, additional_charges="12.00")
        expected = hashlib.sha512(
            f"{params['additional_charges']}|{params['key']}|{params['txnid']}|"
            f"{params['amount']}|{params['productinfo']}|{params['firstname']}|"
            f"{params['email']}|{params['udf1']}|{params['udf2']}|{params['udf3']}|"
            f"{params['udf4']}|{params['udf5']}||||||eCwWELxi".encode()
        ).hexdigest()
        self.assertEqual(payu_sdk.Hasher.generate_hash(params), expected)

    def test_validate_hash_with_additional_charges(self):
        """The reverse hash starts with the charge amount, then SALT, then status."""
        import hashlib

        params = dict(parameters, additional_charges="12.00", status="success")
        expected = hashlib.sha512(
            f"{params['additional_charges']}|eCwWELxi|success||||||{params['udf5']}|"
            f"{params['udf4']}|{params['udf3']}|{params['udf2']}|{params['udf1']}|"
            f"{params['email']}|{params['firstname']}|{params['productinfo']}|"
            f"{params['amount']}|{params['txnid']}|{params['key']}".encode()
        ).hexdigest()
        self.assertEqual(payu_sdk.Hasher.validate_hash(params), expected)

    def test_validate_hash(self):
        result = payu_sdk.Hasher.validate_hash(parameters)
        self.assertEqual(result, reverse_hash)
        self.assertEqual(len(parameters['key']), 6)
        self.assertIsNot(parameters['key'], "", "key should not be empty")
        self.assertIsNot(parameters['txnid'], "", "txnid should not be empty")
        self.assertIsNot(parameters['amount'], "", "amount should not be empty")
        self.assertIsNot(parameters['productinfo'], "", "productinfo should not be empty")
        self.assertLess(len(parameters['txnid']), 35, "Length of txnid is allowed to 35")
        self.assertLess(len(parameters['udf1']), 65, "Length of udf1 is allowed to 65")
        self.assertLess(len(parameters['udf2']), 65, "Length of udf2 is allowed to 65")
        self.assertLess(len(parameters['udf3']), 65, "Length of udf3 is allowed to 65")
        self.assertLess(len(parameters['udf4']), 65, "Length of udf4 is allowed to 65")
        self.assertLess(len(parameters['udf5']), 65, "Length of udf5 is allowed to 65")


class TestPayUClient(unittest.TestCase):

    def test_accepts_key_and_salt(self):
        """The documented payUClient("<key>", "<salt>") call reaches Hasher."""
        payu_sdk.payUClient("gtKFFx", "eCwWELxi")
        self.assertEqual(payu_sdk.base.Base().get_params(), ("gtKFFx", "eCwWELxi"))

    def test_accepts_credentials_dict(self):
        """The older dict form keeps working."""
        payu_sdk.payUClient({"key": "anotherKey", "salt": "anotherSalt"})
        self.assertEqual(payu_sdk.base.Base().get_params(), ("anotherKey", "anotherSalt"))
