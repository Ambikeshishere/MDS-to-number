import hashlib
import sys
import time
import multiprocessing as mp

START = 6000000000
END   = 9999999999
TOTAL = END - START + 1  # 4 billion numbers


def md5_of(number: str) -> str:
    return hashlib.md5(number.encode()).hexdigest()


def worker(args):
    """Each worker checks a chunk of numbers."""
    chunk_start, chunk_end, target_md5 = args

    for num in range(chunk_start, chunk_end + 1):
        if hashlib.md5(str(num).encode()).hexdigest() == target_md5:
            return num  # Found!

    return None


def brute_force_fast(target_md5: str):
    target_md5 = target_md5.strip().lower()

    # Validate MD5 format
    if len(target_md5) != 32 or not all(c in "0123456789abcdefABCDEF" for c in target_md5):
        print("❌ Invalid MD5! 32 hex characters hone chahiye.")
        return None

    cpu_count = mp.cpu_count()
    chunk_size = TOTAL // cpu_count

    print(f"\n🔍 Target MD5  : {target_md5}")
    print(f"📊 Range       : {START:,} → {END:,}")
    print(f"🔢 Total       : {TOTAL:,} numbers")
    print(f"⚡ CPU cores   : {cpu_count}")
    print(f"📦 Chunk size  : {chunk_size:,} per core")
    print("-" * 50)
    print("🚀 Search shuru ho rahi hai...\n")

    # Build chunks for each CPU core
    chunks = []
    for i in range(cpu_count):
        c_start = START + i * chunk_size
        c_end   = c_start + chunk_size - 1 if i < cpu_count - 1 else END
        chunks.append((c_start, c_end, target_md5))

    start_time = time.time()

    with mp.Pool(processes=cpu_count) as pool:
        # Progress tracking in main process
        results = pool.map_async(worker, chunks)

        # Show progress while waiting
        while not results.ready():
            elapsed = time.time() - start_time
            print(f"\r⏳ Searching... {elapsed:.1f}s elapsed", end="", flush=True)
            time.sleep(0.5)

        output = results.get()

    elapsed = time.time() - start_time
    print()  # newline after progress

    for result in output:
        if result is not None:
            speed = TOTAL / elapsed
            print(f"\n✅ FOUND!  →  {result}")
            print(f"⏱️  Time     : {elapsed:.2f} seconds")
            print(f"⚡ Speed    : {speed:,.0f} numbers/sec")
            return str(result)

    print(f"\n❌ Nahi mila. ({elapsed:.2f}s mein {TOTAL:,} numbers check kiye)")
    return None


if __name__ == "__main__":
    print("=" * 50)
    print("   MD5 → Indian Phone Number")
    print("   Brute Force | 6000000000 - 9999999999")
    print("=" * 50)

    if len(sys.argv) > 1:
        target = sys.argv[1]
    else:
        target = input("\nMD5 hash daalo: ").strip()

    brute_force_fast(target)