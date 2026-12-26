/* SHA-256 adapter for replay seals and native checkpoints. */
#ifndef LIP_REPLAY_DIGEST_H
#define LIP_REPLAY_DIGEST_H

#include <stdint.h>
#include <stdio.h>
#ifdef _WIN32
#include <windows.h>
#include <wincrypt.h>
#elif defined(LIP_REPLAY_OPENSSL)
#include <openssl/evp.h>
#endif

/* Hash from the beginning of a file and leave it positioned there. */
static inline int lip_replay_digest(FILE *file, unsigned char digest[32], uint64_t *size)
{
#if defined(_WIN32) || defined(LIP_REPLAY_OPENSSL)
  if (fseek(file,0,SEEK_SET)) return 0;
  *size = 0;
#ifdef _WIN32
  HCRYPTPROV provider = 0;
  HCRYPTHASH hash = 0;
  int ok = CryptAcquireContextA(&provider,NULL,NULL,PROV_RSA_AES,CRYPT_VERIFYCONTEXT) &&
           CryptCreateHash(provider,CALG_SHA_256,0,0,&hash);
#else
  EVP_MD_CTX *hash = EVP_MD_CTX_new();
  int ok = hash && EVP_DigestInit_ex(hash,EVP_sha256(),NULL) == 1;
#endif
  unsigned char block[8192];
  while (ok) {
    const size_t count = fread(block,1,sizeof block,file);
    if (!count) break;
    if (UINT64_MAX - *size < count) { ok = 0; break; }
    *size += count;
#ifdef _WIN32
    ok = CryptHashData(hash,block,(DWORD)count,0) != 0;
#else
    ok = EVP_DigestUpdate(hash,block,count) == 1;
#endif
  }
  ok = ok && !ferror(file);
#ifdef _WIN32
  DWORD length = 32;
  ok = ok && CryptGetHashParam(hash,HP_HASHVAL,digest,&length,0) && length == 32;
  if (hash) CryptDestroyHash(hash);
  if (provider) CryptReleaseContext(provider,0);
#else
  unsigned int length = 0;
  ok = ok && EVP_DigestFinal_ex(hash,digest,&length) == 1 && length == 32;
  EVP_MD_CTX_free(hash);
#endif
  return fseek(file,0,SEEK_SET) == 0 && ok;
#else
  (void)file;
  (void)digest;
  (void)size;
  return 0;
#endif
}

#endif
