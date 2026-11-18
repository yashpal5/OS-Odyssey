# User Authentication & Password Hashing

## A. Learning Objectives
- Formulate the role of User Authentication in binding an active process to a verified human identity.
- Analyze the 4 fundamental authentication factors:
  1. **Knowledge Factor**: Something you know (Passwords, Passphrases, PINs)
  2. **Possession Factor**: Something you have (Smartcards, Hardware OTP Fobs, SMS/Authenticator Apps)
  3. **Inherence Factor**: Something you are (Biometrics: Fingerprint, Retina, Facial recognition)
  4. **Context Factor**: Where you are (IP subnet, GPS geolocation, device posture)
- Master cryptographic password storage: **Cryptographic Hashes (SHA-256, Argon2, bcrypt)**, **Salting**, and defense against Rainbow Table attacks.

## B. Cryptographic Password Storage & Salting

```mermaid
flowchart TD
    subgraph Registration["1. User Registration"]
        Pass["User Plaintext Password: 'Secret123'"] --> SaltGen["Generate Cryptographically Secure Random Salt: 'x9#k2!Lq'"]
        Pass & SaltGen --> HashFunc["Slow Cryptographic Hash (Argon2id / bcrypt)"]
        HashFunc --> Digest["Hash Digest: '$argon2id$v=19$...$'"]
        Digest & SaltGen --> DB["Store [Username, Salt, Hash] in Database (NEVER PLAINTEXT!)"]
    end

    subgraph Verification["2. Login Verification"]
        InputPass["Login Attempt: 'Secret123'"] --> FetchSalt["Fetch stored Salt from DB"]
        InputPass & FetchSalt --> ReHash["Run identical Hash Function"]
        ReHash --> Compare{"Recomputed Hash == Stored Hash?"}
        Compare -- Yes --> Grant["AUTHENTICATED"]
        Compare -- No --> Deny["REJECT ACCESS"]
    end
```

### Why Salting is Crucial:
1. **Identical Passwords Produce Different Hashes**: If Alice and Bob both choose `password123`, unique random salts ensure their database hashes look completely different.
2. **Defeats Precomputed Rainbow Tables**: Attackers cannot look up precomputed hash tables because the salt must be included in the hash calculation.
3. **Key Stretching**: Modern algorithms (Argon2, bcrypt, scrypt) deliberately consume CPU iterations and memory to make offline brute-force attacks computationally infeasible.

## C. Multi-Factor Authentication (MFA)
- True MFA requires credentials from **two or more distinct factors** (e.g., Password [Knowledge] + TOTP Authenticator Code [Possession]).
- Presenting two things from the same factor (e.g., password + mother's maiden name) is **not** MFA; it is simply two knowledge-based checks.
