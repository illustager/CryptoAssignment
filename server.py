"""
FastAPI 后端 — 素数研究 Web 服务。
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import time

from core.prime_gen import generate_prime, generate_prime_batch
from core.primality import run_primality_tests
from core.factor import factorize

app = FastAPI(title="素数研究与分析工具")


# ─── 请求/响应模型 ───────────────────────────────────────────────

class PrimeGenRequest(BaseModel):
    bits: int = Field(512, ge=8, le=4096)
    rounds: int = Field(40, ge=5, le=200)
    count: int = Field(1, ge=1, le=500)


class PrimeGenResponse(BaseModel):
    primes: list[dict]
    elapsed_ms: float


class PrimalityTestRequest(BaseModel):
    n: str  # 十进制数字字符串
    rounds: int = Field(40, ge=5, le=200)


class PrimalityTestResponse(BaseModel):
    n: str
    rounds: int
    decimal_digits: int
    bit_length: int
    miller_rabin: dict
    fermat: dict
    solovay_strassen: dict
    verdict: str
    notes: str = ""


class FactorRequest(BaseModel):
    n: str
    timeout_s: float = Field(30.0, ge=1, le=300)
    method: str = "auto"


class FactorResponse(BaseModel):
    n: str
    factors: list[dict]
    complete: bool
    elapsed_ms: float
    log: list[str]


class StatsRequest(BaseModel):
    bits: int = Field(32, ge=8, le=128)
    count: int = Field(100, ge=10, le=500)


class StatsResponse(BaseModel):
    primes: list[int]
    gaps: list[int]
    avg_gap: float
    max_gap: int
    density: float
    min_val: int
    max_val: int
    elapsed_ms: float


# ─── API 端点 ─────────────────────────────────────────────────────

@app.post("/api/prime/generate", response_model=PrimeGenResponse)
def api_generate_prime(req: PrimeGenRequest):
    start = time.perf_counter()
    if req.count == 1:
        primes = [generate_prime(req.bits, req.rounds)]
    else:
        primes = generate_prime_batch(req.bits, req.count, req.rounds)
    elapsed = (time.perf_counter() - start) * 1000

    result = []
    for p in primes:
        dec_str = str(p)
        result.append({
            "decimal": dec_str,
            "decimal_digits": len(dec_str),
            "bit_length": p.bit_length(),
            "hex": hex(p),
        })
    return PrimeGenResponse(primes=result, elapsed_ms=elapsed)


@app.post("/api/prime/test", response_model=PrimalityTestResponse)
def api_test_primality(req: PrimalityTestRequest):
    try:
        n = int(req.n.replace(" ", "").replace("\n", "").replace("\r", ""))
    except ValueError:
        raise HTTPException(400, "输入不是有效的十进制整数")

    result = run_primality_tests(n, req.rounds)

    return PrimalityTestResponse(
        n=str(n),
        rounds=req.rounds,
        decimal_digits=len(str(n)),
        bit_length=n.bit_length(),
        miller_rabin={"is_prime": result.miller_rabin[0], "elapsed_ms": result.miller_rabin[1]},
        fermat={"is_prime": result.fermat[0], "elapsed_ms": result.fermat[1]},
        solovay_strassen={"is_prime": result.solovay_strassen[0], "elapsed_ms": result.solovay_strassen[1]},
        verdict=result.verdict,
        notes=result.notes,
    )


@app.post("/api/factor", response_model=FactorResponse)
def api_factor(req: FactorRequest):
    try:
        n = int(req.n.replace(" ", "").replace("\n", "").replace("\r", ""))
    except ValueError:
        raise HTTPException(400, "输入不是有效的十进制整数")

    result = factorize(n, req.timeout_s, method=req.method)

    factor_list = []
    for f in result.factors:
        factor_list.append({
            "value": str(f),
            "bit_length": f.bit_length(),
        })

    return FactorResponse(
        n=str(n),
        factors=factor_list,
        complete=result.complete,
        elapsed_ms=result.elapsed_ms,
        log=result.log,
    )


@app.post("/api/stats", response_model=StatsResponse)
def api_stats(req: StatsRequest):
    start = time.perf_counter()
    primes = generate_prime_batch(req.bits, req.count, rounds=20)
    elapsed = (time.perf_counter() - start) * 1000

    sorted_primes = sorted(primes)
    gaps = [sorted_primes[i + 1] - sorted_primes[i] for i in range(req.count - 1)]

    avg_gap = sum(gaps) / len(gaps) if gaps else 0
    max_gap = max(gaps) if gaps else 0
    min_val = min(primes)
    max_val = max(primes)
    density = req.count / (max_val - min_val) if max_val > min_val else 0

    return StatsResponse(
        primes=primes,
        gaps=gaps,
        avg_gap=avg_gap,
        max_gap=max_gap,
        density=density,
        min_val=min_val,
        max_val=max_val,
        elapsed_ms=elapsed,
    )


# ─── 静态文件 ──────────────────────────────────────────────────────

@app.get("/")
def index():
    return FileResponse("static/index.html")


app.mount("/static", StaticFiles(directory="static"), name="static")

@app.middleware("http")
async def no_cache_for_static(request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/static"):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response


# ─── 入口 ──────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
