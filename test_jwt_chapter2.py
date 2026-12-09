# chapter 2 test 1
# access token vs refresh token


# import jwt

# from datetime import datetime, timedelta, timezone
# from jwt.exceptions import InvalidTokenError

# from app.security import (
#     SECRET_KEY,
#     ALGORITHM,
#     create_access_token,
#     create_refresh_token,
#     decode_access_token,
#     decode_refresh_token
# )


# passed = 0
# failed = 0


# def test_accept(label, decoder, token):
#     global passed, failed

#     try:
#         decoder(token)
#         print(f"PASS: {label}")
#         passed += 1
#     except InvalidTokenError:
#         print(f"FAIL: {label}")
#         failed += 1


# def test_reject(label, decoder, token):
#     global passed, failed

#     try:
#         decoder(token)
#         print(f"FAIL: {label}")
#         failed += 1
#     except InvalidTokenError:
#         print(f"PASS: {label}")
#         passed += 1


# def make_token(payload, secret=SECRET_KEY):
#     return jwt.encode(
#         payload,
#         secret,
#         algorithm=ALGORITHM
#     )


# # Create normal tokens
# access_token = create_access_token({
#     "sub": "test_user"
# })

# refresh_token = create_refresh_token({
#     "sub": "test_user"
# })


# print("\n===== TOKEN SEPARATION TESTS =====")

# test_accept(
#     "Access token accepted by access decoder",
#     decode_access_token,
#     access_token
# )

# test_accept(
#     "Refresh token accepted by refresh decoder",
#     decode_refresh_token,
#     refresh_token
# )

# test_reject(
#     "Refresh token rejected by access decoder",
#     decode_access_token,
#     refresh_token
# )

# test_reject(
#     "Access token rejected by refresh decoder",
#     decode_refresh_token,
#     access_token
# )


# print("\n===== ACCESS TOKEN VALIDATION TESTS =====")

# # Expired access token
# expired_token = make_token({
#     "sub": "test_user",
#     "type": "access",
#     "exp": datetime.now(timezone.utc) - timedelta(minutes=5)
# })

# test_reject(
#     "Expired access token rejected",
#     decode_access_token,
#     expired_token
# )


# # Token without subject
# missing_sub_token = make_token({
#     "type": "access",
#     "exp": datetime.now(timezone.utc) + timedelta(minutes=5)
# })

# test_reject(
#     "Token without sub rejected",
#     decode_access_token,
#     missing_sub_token
# )


# # Token without expiration
# missing_exp_token = make_token({
#     "sub": "test_user",
#     "type": "access"
# })

# test_reject(
#     "Token without exp rejected",
#     decode_access_token,
#     missing_exp_token
# )


# # Wrong token type
# wrong_type_token = make_token({
#     "sub": "test_user",
#     "type": "refresh",
#     "exp": datetime.now(timezone.utc) + timedelta(minutes=5)
# })

# test_reject(
#     "Wrong token type rejected",
#     decode_access_token,
#     wrong_type_token
# )


# # Invalid signature
# invalid_signature_token = make_token(
#     {
#         "sub": "test_user",
#         "type": "access",
#         "exp": datetime.now(timezone.utc) + timedelta(minutes=5)
#     },
#     secret="incorrect-test-secret"
# )

# test_reject(
#     "Invalid signature rejected",
#     decode_access_token,
#     invalid_signature_token
# )


# print("\n===== FINAL RESULT =====")
# print(f"Passed: {passed}")
# print(f"Failed: {failed}")
# print(f"Total: {passed + failed}")



# test 2: jwt expiration test


# import json
# import jwt
# import urllib.request
# import urllib.error

# from datetime import datetime, timedelta, timezone

# from app.security import (
#     SECRET_KEY,
#     ALGORITHM,
#     decode_access_token,

# import json
# import jwt
# import urllib.request
# import urllib.error

# from datetime import datetime, timedelta, timezone

# from app.security import (
#     SECRET_KEY,
#     ALGORITHM,
#     decode_access_token,
#     decode_refresh_token
# )

# from jwt.exceptions import InvalidTokenError


# passed = 0
# failed = 0


# def check(label, condition):
#     global passed, failed

#     if condition:
#         print(f"PASS: {label}")
#         passed += 1
#     else:
#         print(f"FAIL: {label}")
#         failed += 1


# def create_expired_token(token_type):
#     return jwt.encode(
#         {
#             "sub": "test_user",
#             "type": token_type,
#             "exp": datetime.now(timezone.utc) - timedelta(minutes=5)
#         },
#         SECRET_KEY,
#         algorithm=ALGORITHM
#     )


# def decoder_rejects(decoder, token):
#     try:
#         decoder(token)
#         return False
#     except InvalidTokenError:
#         return True


# def api_request(method, path, token, body=None):
#     url = f"http://127.0.0.1:8000{path}"

#     headers = {
#         "Authorization": f"Bearer {token}"
#     }

#     data = None

#     if body is not None:
#         headers["Content-Type"] = "application/json"
#         data = json.dumps(body).encode("utf-8")

#     request = urllib.request.Request(
#         url,
#         data=data,
#         headers=headers,
#         method=method
#     )

#     try:
#         with urllib.request.urlopen(request) as response:
#             return response.status

#     except urllib.error.HTTPError as error:
#         return error.code


# # Create deliberately expired tokens
# expired_access = create_expired_token("access")
# expired_refresh = create_expired_token("refresh")


# print("\n===== DECODER EXPIRATION TESTS =====")

# check(
#     "Expired access token rejected by access decoder",
#     decoder_rejects(decode_access_token, expired_access)
# )

# check(
#     "Expired refresh token rejected by refresh decoder",
#     decoder_rejects(decode_refresh_token, expired_refresh)
# )


# print("\n===== ACTUAL API EXPIRATION TESTS =====")

# access_status = api_request(
#     "GET",
#     "/auth/me",
#     expired_access
# )

# check(
#     "Expired access token rejected by /auth/me (401)",
#     access_status == 401
# )


# refresh_status = api_request(
#     "POST",
#     "/auth/refresh",
#     None,
#     {"refresh_token": expired_refresh}
# )

# check(
#     "Expired refresh token rejected by /auth/refresh (401)",
#     refresh_status == 401
# )


# print("\n===== FINAL RESULT =====")
# print(f"Passed: {passed}")
# print(f"Failed: {failed}")
# print(f"Total: {passed + failed}")

#     decode_refresh_token
# )

# from jwt.exceptions import InvalidTokenError


# passed = 0
# failed = 0


# def check(label, condition):
#     global passed, failed

#     if condition:
#         print(f"PASS: {label}")
#         passed += 1
#     else:
#         print(f"FAIL: {label}")
#         failed += 1


# def create_expired_token(token_type):
#     return jwt.encode(
#         {
#             "sub": "test_user",
#             "type": token_type,
#             "exp": datetime.now(timezone.utc) - timedelta(minutes=5)
#         },
#         SECRET_KEY,
#         algorithm=ALGORITHM
#     )


# def decoder_rejects(decoder, token):
#     try:
#         decoder(token)
#         return False
#     except InvalidTokenError:
#         return True


# def api_request(method, path, token, body=None):
#     url = f"http://127.0.0.1:8000{path}"

#     headers = {
#         "Authorization": f"Bearer {token}"
#     }

#     data = None

#     if body is not None:
#         headers["Content-Type"] = "application/json"
#         data = json.dumps(body).encode("utf-8")

#     request = urllib.request.Request(
#         url,
#         data=data,
#         headers=headers,
#         method=method
#     )

#     try:
#         with urllib.request.urlopen(request) as response:
#             return response.status

#     except urllib.error.HTTPError as error:
#         return error.code


# # Create deliberately expired tokens
# expired_access = create_expired_token("access")
# expired_refresh = create_expired_token("refresh")


# print("\n===== DECODER EXPIRATION TESTS =====")

# check(
#     "Expired access token rejected by access decoder",
#     decoder_rejects(decode_access_token, expired_access)
# )

# check(
#     "Expired refresh token rejected by refresh decoder",
#     decoder_rejects(decode_refresh_token, expired_refresh)
# )


# print("\n===== ACTUAL API EXPIRATION TESTS =====")

# access_status = api_request(
#     "GET",
#     "/auth/me",
#     expired_access
# )

# check(
#     "Expired access token rejected by /auth/me (401)",
#     access_status == 401
# )


# refresh_status = api_request(
#     "POST",
#     "/auth/refresh",
#     None,
#     {"refresh_token": expired_refresh}
# )

# check(
#     "Expired refresh token rejected by /auth/refresh (401)",
#     refresh_status == 401
# )


# print("\n===== FINAL RESULT =====")
# print(f"Passed: {passed}")
# print(f"Failed: {failed}")
# print(f"Total: {passed + failed}")





# test 3:  test_jwt_signatures


# import json
# import urllib.request
# import urllib.error
# import jwt

# from datetime import datetime, timedelta, timezone
# from jwt.exceptions import InvalidTokenError

# from app.security import (
#     SECRET_KEY,
#     ALGORITHM,
#     create_access_token,
#     create_refresh_token,
#     decode_access_token,
#     decode_refresh_token
# )


# passed = 0
# failed = 0


# def check(label, condition):
#     global passed, failed

#     if condition:
#         print(f"PASS: {label}")
#         passed += 1
#     else:
#         print(f"FAIL: {label}")
#         failed += 1


# def decoder_rejects(decoder, token):
#     try:
#         decoder(token)
#         return False
#     except InvalidTokenError:
#         return True


# def tamper_signature(token):
#     header, payload, signature = token.split(".")

#     replacement = "A" if signature[0] != "A" else "B"

#     modified_signature = replacement + signature[1:]

#     return f"{header}.{payload}.{modified_signature}"


# def tamper_payload(token):
#     header, payload, signature = token.split(".")

#     original_payload = jwt.decode(
#         token,
#         options={
#             "verify_signature": False,
#             "verify_exp": False
#         },
#         algorithms=[ALGORITHM]
#     )

#     original_payload["sub"] = "admin"

#     modified_payload = jwt.utils.base64url_encode(
#         json.dumps(original_payload).encode("utf-8")
#     ).decode("utf-8")

#     return f"{header}.{modified_payload}.{signature}"


# def create_wrong_key_token(token_type):
#     claims = {
#         "sub": "test_user",
#         "type": token_type,
#         "exp": datetime.now(timezone.utc) + timedelta(minutes=10)
#     }

#     return jwt.encode(
#         claims,
#         "this-is-a-different-test-signing-key",
#         algorithm=ALGORITHM
#     )


# def api_request(method, path, token=None, body=None):
#     url = f"http://127.0.0.1:8000{path}"

#     headers = {}

#     if token:
#         headers["Authorization"] = f"Bearer {token}"

#     data = None

#     if body is not None:
#         headers["Content-Type"] = "application/json"
#         data = json.dumps(body).encode("utf-8")

#     request = urllib.request.Request(
#         url,
#         data=data,
#         headers=headers,
#         method=method
#     )

#     try:
#         with urllib.request.urlopen(request) as response:
#             return response.status

#     except urllib.error.HTTPError as error:
#         return error.code


# # Create legitimate tokens for testing.
# valid_access = create_access_token({"sub": "test_user"})
# valid_refresh = create_refresh_token({"sub": "test_user"})

# # Create modified and incorrectly signed tokens.
# modified_payload_access = tamper_payload(valid_access)
# modified_signature_access = tamper_signature(valid_access)

# modified_signature_refresh = tamper_signature(valid_refresh)

# wrong_key_access = create_wrong_key_token("access")
# wrong_key_refresh = create_wrong_key_token("refresh")


# print("\n===== VALID SIGNATURE TESTS =====")

# check(
#     "Valid access token is accepted",
#     decode_access_token(valid_access).get("sub") == "test_user"
# )

# check(
#     "Valid refresh token is accepted",
#     decode_refresh_token(valid_refresh).get("sub") == "test_user"
# )


# print("\n===== SIGNATURE TAMPERING TESTS =====")

# check(
#     "Modified access-token payload is rejected",
#     decoder_rejects(decode_access_token, modified_payload_access)
# )

# check(
#     "Modified access-token signature is rejected",
#     decoder_rejects(decode_access_token, modified_signature_access)
# )

# check(
#     "Modified refresh-token signature is rejected",
#     decoder_rejects(decode_refresh_token, modified_signature_refresh)
# )


# print("\n===== INCORRECT SIGNING KEY TESTS =====")

# check(
#     "Access token signed with another key is rejected",
#     decoder_rejects(decode_access_token, wrong_key_access)
# )

# check(
#     "Refresh token signed with another key is rejected",
#     decoder_rejects(decode_refresh_token, wrong_key_refresh)
# )


# print("\n===== ACTUAL API SECURITY TESTS =====")

# access_status = api_request(
#     "GET",
#     "/auth/me",
#     modified_signature_access
# )

# check(
#     "Tampered access token rejected by /auth/me (401)",
#     access_status == 401
# )

# refresh_status = api_request(
#     "POST",
#     "/auth/refresh",
#     body={"refresh_token": wrong_key_refresh}
# )

# check(
#     "Wrong-key refresh token rejected by /auth/refresh (401)",
#     refresh_status == 401
# )


# print("\n===== FINAL RESULT =====")
# print(f"Passed: {passed}")
# print(f"Failed: {failed}")
# print(f"Total: {passed + failed}")



# test 4:  configuration test for secret key length

# import jwt

# from datetime import datetime, timedelta, timezone

# from app.security import (
#     SECRET_KEY,
#     ALGORITHM,
#     create_access_token,
#     decode_access_token
# )

# from jwt.exceptions import InvalidTokenError


# passed = 0
# failed = 0


# def check(label, condition):
#     global passed, failed

#     if condition:
#         print(f"PASS: {label}")
#         passed += 1
#     else:
#         print(f"FAIL: {label}")
#         failed += 1


# def decoder_rejects(token):
#     try:
#         decode_access_token(token)
#         return False
#     except InvalidTokenError:
#         return True


# print("\n===== SECRET KEY CONFIGURATION =====")

# check("SECRET_KEY exists", bool(SECRET_KEY))

# check(
#     "SECRET_KEY contains at least 32 bytes",
#     len(SECRET_KEY.encode("utf-8")) >= 32
# )


# print("\n===== ALGORITHM CONFIGURATION =====")

# check("Application uses HS256", ALGORITHM == "HS256")

# valid_token = create_access_token({"sub": "test_user"})

# header = jwt.get_unverified_header(valid_token)

# check(
#     "Generated access token uses HS256",
#     header.get("alg") == "HS256"
# )


# print("\n===== ALGORITHM RESTRICTION TEST =====")

# wrong_algorithm_token = jwt.encode(
#     {
#         "sub": "test_user",
#         "type": "access",
#         "exp": datetime.now(timezone.utc) + timedelta(minutes=10)
#     },
#     SECRET_KEY,
#     algorithm="HS384"
# )

# check(
#     "Token signed with HS384 is rejected",
#     decoder_rejects(wrong_algorithm_token)
# )


# print("\n===== FINAL RESULT =====")
# print(f"Passed: {passed}")
# print(f"Failed: {failed}")
# print(f"Total: {passed + failed}")



# test 5:   full test audit:



import json
import secrets
import urllib.request
import urllib.error
import jwt

from datetime import datetime, timedelta, timezone

from app.security import SECRET_KEY, ALGORITHM


BASE_URL = "http://127.0.0.1:8000"

passed = 0
failed = 0


def check(label, actual_status, expected_status=401):
    global passed, failed

    success = actual_status == expected_status

    if success:
        print(f"PASS: {label} (HTTP {actual_status})")
        passed += 1
    else:
        print(
            f"FAIL: {label} "
            f"(Expected {expected_status}, received {actual_status})"
        )
        failed += 1


def make_token(claims, key=SECRET_KEY, algorithm=ALGORITHM):
    return jwt.encode(
        claims,
        key,
        algorithm=algorithm
    )


def future_expiration():
    return datetime.now(timezone.utc) + timedelta(minutes=10)


def past_expiration():
    return datetime.now(timezone.utc) - timedelta(minutes=5)


def send_request(method, path, token=None, body=None):
    url = BASE_URL + path

    headers = {
        "Accept": "application/json"
    }

    if token is not None:
        headers["Authorization"] = f"Bearer {token}"

    data = None

    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=data,
        headers=headers,
        method=method
    )

    try:
        with urllib.request.urlopen(request) as response:
            return response.status

    except urllib.error.HTTPError as error:
        return error.code


def tamper_signature(token):
    header, payload, signature = token.split(".")

    replacement = "A" if signature[0] != "A" else "B"

    changed_signature = replacement + signature[1:]

    return f"{header}.{payload}.{changed_signature}"


print("\n===== JWT FINAL API AUDIT =====")


# 1. Missing subject claim
missing_sub_token = make_token({
    "type": "access",
    "exp": future_expiration()
})

status = send_request(
    "GET",
    "/auth/me",
    token=missing_sub_token
)

check("Missing sub claim", status)


# 2. Missing expiration claim
missing_exp_token = make_token({
    "sub": "test_user",
    "type": "access"
})

status = send_request(
    "GET",
    "/auth/me",
    token=missing_exp_token
)

check("Missing exp claim", status)


# 3. Expired access token
expired_access_token = make_token({
    "sub": "test_user",
    "type": "access",
    "exp": past_expiration()
})

status = send_request(
    "GET",
    "/auth/me",
    token=expired_access_token
)

check("Expired access token", status)


# 4. Expired refresh token
expired_refresh_token = make_token({
    "sub": "test_user",
    "type": "refresh",
    "exp": past_expiration()
})

status = send_request(
    "POST",
    "/auth/refresh",
    body={
        "refresh_token": expired_refresh_token
    }
)

check("Expired refresh token", status)


# 5. Tampered signature
valid_access_token = make_token({
    "sub": "test_user",
    "type": "access",
    "exp": future_expiration()
})

tampered_token = tamper_signature(valid_access_token)

status = send_request(
    "GET",
    "/auth/me",
    token=tampered_token
)

check("Tampered signature", status)


# 6. Incorrect signing key
wrong_key = secrets.token_urlsafe(48)

wrong_key_token = make_token(
    {
        "sub": "test_user",
        "type": "access",
        "exp": future_expiration()
    },
    key=wrong_key
)

status = send_request(
    "GET",
    "/auth/me",
    token=wrong_key_token
)

check("Incorrect signing key", status)


# 7. Unsupported algorithm
unsupported_algorithm_token = make_token(
    {
        "sub": "test_user",
        "type": "access",
        "exp": future_expiration()
    },
    key=secrets.token_bytes(64),
    algorithm="HS384"
)

status = send_request(
    "GET",
    "/auth/me",
    token=unsupported_algorithm_token
)

check("Unsupported algorithm", status)


# 8. Unknown username in a valid token
unknown_user_token = make_token({
    "sub": "__jwt_audit_unknown_user__",
    "type": "access",
    "exp": future_expiration()
})

status = send_request(
    "GET",
    "/auth/me",
    token=unknown_user_token
)

check("Unknown username in a valid token", status)


print("\n===== FINAL RESULT =====")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Total: {passed + failed}")
