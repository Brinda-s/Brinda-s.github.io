#!/usr/bin/env python3
"""Builds every page of the portfolio from the content below.

Edit the text in this file, then run:   python3 build.py
It writes index.html, work.html, experience.html, about.html and projects/*.html.
"""
from pathlib import Path
from html import escape

ROOT = Path(__file__).parent
GITHUB = "https://github.com/Brinda-s"
LINKEDIN = "https://linkedin.com/in/brinda-ms"

# ───────────────────────── Main projects (each gets its own page) ─────────────────────────
# Visual parts marked data-step="n" appear at step n of "How it works".

REDIS_TRY = f'''
  <section class="wrap block try" data-redis>
    <div class="block-head"><h2>Try it</h2><p class="hint">Runs in your browser</p></div>
    <div class="cli">
      <div class="term-bar"><span>redis-cli · browser demo</span></div>
      <div class="cli-out" aria-live="polite"></div>
      <form class="cli-in"><label for="cli-cmd">127.0.0.1:6379&gt;</label><input id="cli-cmd" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="type a command, e.g. PING"></form>
    </div>
    <div class="cli-try"><span>Try:</span><button type="button">PING</button><button type="button">SET name Brinda</button><button type="button">GET name</button><button type="button">INCR visits</button><button type="button">RPUSH queue a b c</button><button type="button">LRANGE queue 0 -1</button><button type="button">ZADD langs 1 java 2 cuda</button><button type="button">ZRANGE langs 0 -1 WITHSCORES</button><button type="button">HELP</button></div>
    <p class="cli-note">This is a small JavaScript version of a few commands so you can try it here. The real server is written in Java, speaks the Redis wire protocol and works with the official redis-cli. <a href="{GITHUB}/redis-server">See the code ↗</a></p>
  </section>'''

PROJECTS = [
  dict(
    slug="tinyserve", group="ai", category="LLM inference", title="tinyserve",
    repo=f"{GITHUB}/tinyserve",
    summary="A small LLM inference engine, built from scratch to learn how production serving systems like vLLM work.",
    tech=["Python", "PyTorch", "CUDA"],
    results=[("17×", "throughput vs. one-at-a-time serving"),
             ("0.97 s", "median time to first token, down from 132 s"),
             ("98%", "of KV-cache memory in use, up from ~50%")],
    visual='''
      <div class="shot light">
        <p class="shot-title">Throughput <span>tokens / sec · 64 requests · same memory · Tesla T4</span></p>
        <div class="bars" style="--max:593">
          <div class="row" data-step="1"><span>One at a time</span><div class="track"><i style="--v:34"></i></div><em>34</em></div>
          <div class="row" data-step="2"><span>Static batching</span><div class="track"><i style="--v:342"></i></div><em>342</em></div>
          <div class="row" data-step="3"><span>Continuous</span><div class="track"><i style="--v:506"></i></div><em>506</em></div>
          <div class="row hi" data-step="4"><span>Paged KV cache</span><div class="track"><i style="--v:593"></i></div><em>593</em></div>
        </div>
        <p class="shot-foot" data-step="4">Median time to first token <b>132 s → 0.97 s</b></p>
      </div>''',
    steps=[
      ("Baseline", "One request at a time",
       "Qwen2.5-0.5B written from scratch in plain PyTorch and verified token-for-token against Hugging Face. Served one request at a time, the GPU sits mostly idle: <b>34 tokens/sec</b>."),
      ("Static batching", "Run many requests together",
       "An extra request in a batch costs the GPU almost nothing, so throughput jumps <b>10×</b>. The catch: every batch waits for its longest answer."),
      ("Continuous batching", "Let requests join and leave every step",
       "Finished requests leave and waiting ones join on the very next step, so the GPU never idles behind the slowest answer: <b>506 tokens/sec</b>."),
      ("Paged KV cache", "Allocate memory in pages, like an OS",
       "Memory is handed out in 16-token blocks instead of reserved up front, so <b>54 requests fit where 21 did</b>. Result: <b>593 tokens/sec, 17× the baseline</b>, with identical outputs."),
    ]),
  dict(
    slug="gpu-kernels", group="ai", category="GPU programming", title="gpu-kernels",
    repo=f"{GITHUB}/gpu-kernels",
    summary="Matrix multiply, softmax, LayerNorm and FlashAttention written from scratch in CUDA, optimized one bottleneck at a time.",
    tech=["CUDA", "C++", "Nsight Compute", "PyTorch"],
    results=[("94%", "of cuBLAS on fp32 matrix multiply (98% at 2048³)"),
             ("18×", "faster attention than unfused cuBLAS + softmax"),
             ("8", "matmul versions, each tested and profiled")],
    visual='''
      <div class="shot dark">
        <p class="shot-title">Matrix multiply, version by version</p>
        <ol class="ladder">
          <li data-step="1"><code>v0</code>One thread per output</li>
          <li data-step="2"><code>v1–2</code>Coalesced reads + shared-memory tiles</li>
          <li data-step="3"><code>v3–4</code>Register tiles + float4 loads</li>
          <li data-step="4"><code>v5–7</code>Tensor cores + double buffering</li>
        </ol>
        <div class="bars" style="--max:130">
          <div class="row" data-step="3"><span>cuBLAS</span><div class="track"><i style="--v:100"></i></div><em>100%</em></div>
          <div class="row hi" data-step="3"><span>Mine (fp32)</span><div class="track"><i style="--v:94"></i></div><em>94%</em></div>
          <div class="row hi" data-step="4"><span>FlashAttention</span><div class="track"><i style="--v:124"></i></div><em>1.26×</em></div>
        </div>
      </div>''',
    steps=[
      ("Naive", "One thread per output",
       "The obvious version: each thread computes one output number. Correct, but almost all of its time is spent <b>waiting on memory</b>."),
      ("Memory access", "Read memory the way the GPU wants",
       "Neighbouring threads read neighbouring addresses, and tiles are staged in fast shared memory so each value is <b>fetched once and reused many times</b>."),
      ("Register tiling", "Give every thread more work",
       "Each thread computes a small block of outputs in registers using 4-wide loads. Nsight Compute confirmed each fix. Result: <b>94% of cuBLAS</b>, and 98% at 2048³."),
      ("Tensor cores", "Use the special hardware and never wait",
       "Tensor-core math with double buffering overlaps loading and computing. Fused FlashAttention never writes the attention matrix to memory: <b>up to 18× faster</b> than unfused attention and 21–26% faster than PyTorch."),
    ]),
  dict(
    extra=REDIS_TRY,
    slug="redis", group="backend", category="Databases", title="Redis, from scratch",
    repo=f"{GITHUB}/redis-server",
    summary="A Redis-compatible in-memory database in Java, built with nothing but the JDK and raw TCP sockets.",
    tech=["Java", "TCP sockets", "Multithreading"],
    results=[("8k+", "requests per second"),
             ("100", "concurrent clients"),
             ("RESP", "wire protocol: works with the real redis-cli")],
    visual='''
      <div class="shot term">
        <div class="term-bar"><span>redis-cli → my server :6379</span></div>
        <pre><span data-step="1"><b>$</b> redis-cli PING
<span class="out">PONG</span>
</span><span data-step="2"><b>$</b> redis-cli ZADD langs 1 java 2 cuda
<span class="out">(integer) 2</span>
<b>$</b> redis-cli ZRANGE langs 0 -1
<span class="out">1) "java"  2) "cuda"</span>
</span><span data-step="3"><b>&gt;</b> MULTI
<b>&gt;</b> INCR visits
<span class="out">QUEUED</span>
<b>&gt;</b> EXEC
<span class="out">1) (integer) 1</span>
</span><span data-step="4"><b>$</b> redis-cli INFO replication
<span class="out">role:master  connected_slaves:1</span>
</span></pre>
      </div>''',
    steps=[
      ("Protocol", "Speak Redis's wire format",
       "Parses RESP straight off TCP sockets and replies in kind, so the <b>official redis-cli connects unmodified</b>."),
      ("Data types", "Every core Redis structure",
       "Strings, lists, streams, sorted sets and geospatial commands, including <b>blocking reads</b> on lists and streams."),
      ("Transactions", "Run commands as one unit",
       "<code>MULTI</code>/<code>EXEC</code> batch commands, <code>WATCH</code> aborts if a key changed underneath, and clients can <b>pub/sub</b> on channels."),
      ("Durability", "Survive restarts, stay in sync",
       "Every write goes to an <b>append-only file</b> replayed on startup, and a master streams writes to <b>replicas</b>. Sustains <b>8k+ requests/sec</b> under 100 clients."),
    ]),
  dict(
    slug="pipeline", group="backend", category="MLOps", title="Cloud delivery pipeline",
    repo=f"{GITHUB}/autonomous-cloud-delivery-pipeline",
    summary="A CI/CD platform that tests, packages and promotes ML models from dev to production on Azure.",
    tech=["Python", "GitHub Actions", "Docker", "Azure", "Bicep"],
    results=[("3", "environments with approval gates"),
             ("Auto", "rollback on failed smoke tests"),
             ("0", "cloud secrets stored, via OIDC")],
    visual='''
      <img class="shot img" src="{P}img/pipeline.jpg" alt="Pipeline: test, train, quality gate, Docker build and scan, push; then dev, staging and production with approvals and automatic rollback" width="1400" height="1400">''',
    steps=[
      ("Quality gate", "Bad models never get built",
       "Every push retrains the model and checks <b>accuracy, F1 and a SHA-256 of the artifact</b>. Anything off stops the pipeline."),
      ("Build & scan", "Ship exactly what passed",
       "The approved model is baked into a non-root Docker image, <b>CVE-scanned with Trivy</b> and pinned by digest."),
      ("Promote", "Dev → staging → production",
       "Deploys to dev automatically; staging and production each need a <b>reviewer's approval</b>."),
      ("Recover", "Roll back and keep a record",
       "A failed smoke test <b>restores the last healthy release</b>. Every action is written to a hash-chained audit log."),
    ]),
  dict(
    slug="kafka", group="backend", category="Messaging", title="Kafka, from scratch",
    repo=f"{GITHUB}/kafka-build",
    summary="A Kafka-compatible message broker in Java that speaks Kafka's binary wire protocol.",
    tech=["Java", "TCP sockets", "Binary protocols"],
    results=[("3k+", "messages per second"),
             ("50", "concurrent producers"),
             ("3", "core APIs: Produce, Fetch, Metadata")],
    visual='''
      <div class="shot light">
        <p class="shot-title">Topic <code>events</code> <span>each partition is an append-only log</span></p>
        <div class="log">
          <div><span>P0</span><i></i><i></i><i></i><i data-step="2"></i><i data-step="3"></i><i data-step="3"></i><i data-step="4"></i><i class="new" data-step="4"></i></div>
          <div><span>P1</span><i></i><i></i><i data-step="2"></i><i data-step="3"></i><i data-step="4"></i><i class="new" data-step="4"></i></div>
          <div><span>P2</span><i></i><i></i><i></i><i></i><i data-step="3"></i><i data-step="4"></i><i data-step="4"></i><i class="new" data-step="4"></i></div>
        </div>
        <p class="shot-foot">offset 0 → n · consumers read from any offset</p>
      </div>''',
    steps=[
      ("The log", "A log, not a queue",
       "Each partition is an <b>append-only log</b>. Consumers track their own offsets, so many can read the same data at their own pace."),
      ("Protocol", "Decode Kafka's binary format",
       "Parses each request's API key, version and correlation ID, and <b>negotiates supported versions</b> so real Kafka clients can connect."),
      ("Produce & Fetch", "Write batches, read from anywhere",
       "Producers append record batches, consumers fetch from any offset, and Metadata tells clients which topics and partitions exist."),
      ("Under load", "Keep messages flowing",
       "Persistent TCP connections keep <b>50 producers streaming at 3k+ messages/sec</b>."),
    ]),
  dict(
    slug="shell", group="backend", category="Operating systems", title="A Unix shell",
    repo=f"{GITHUB}/posix-shell",
    summary="A POSIX-style shell in Java: parsing, pipelines, redirection and background jobs, with no shell libraries.",
    tech=["Java", "ExecutorService", "Maven"],
    results=[("18", "builtin commands"),
             ("Unbounded", "pipeline length"),
             ("100+", "concurrent background jobs")],
    visual='''
      <div class="shot term">
        <div class="term-bar"><span>posix-shell</span></div>
        <pre><span data-step="1"><b>$</b> echo "hello  world" 'and $HOME'
<span class="out">hello  world and $HOME</span>
</span><span data-step="2"><b>$</b> cat access.log | grep 500 | sort | wc -l
<span class="out">42</span>
</span><span data-step="3"><b>$</b> ls missing 2&gt; errors.txt
<b>$</b> export NAME=brinda &amp;&amp; echo $NAME
<span class="out">brinda</span>
</span><span data-step="4"><b>$</b> ./train.sh &amp;
<span class="out">[1] 4021</span>
<b>$</b> jobs
<span class="out">[1]+ Running   ./train.sh</span>
</span></pre>
      </div>''',
    steps=[
      ("Parsing", "Turn a line into a command",
       "A tokenizer applies the <b>quoting and escaping rules</b> that make <code>'$HOME'</code> and <code>\"$HOME\"</code> mean different things, then a parser validates the syntax."),
      ("Pipelines", "Connect programs end to end",
       "Chains <b>any number of commands</b> with <code>|</code>, wiring each one's output into the next one's input."),
      ("Redirection", "Send output where you want",
       "<code>&gt;</code>, <code>&gt;&gt;</code>, <code>&lt;</code> and <code>2&gt;</code> redirect output and errors, and <code>$VAR</code> expands environment variables."),
      ("Background jobs", "Keep working while things run",
       "A trailing <code>&amp;</code> hands the job to a thread pool: <b>100+ jobs at once</b>, tracked with <code>jobs</code>."),
    ]),
]

# ───────────────────────── Smaller projects (cards on the Work page) ─────────────────────────
# Smaller projects: same format as the main ones, so each gets its own walkthrough page.
def _heat():
    # Illustrative court-coverage heatmap: busier near the net and the back corners.
    vals = [.15,.25,.35,.30,.30,.35,.25,.15, .20,.35,.55,.45,.45,.55,.35,.20, .25,.45,.70,.85,.85,.70,.45,.25,
            .20,.30,.45,.40,.40,.45,.30,.20, .55,.40,.30,.25,.25,.30,.40,.55]
    return "".join(f'<i style="--a:{v}"></i>' for v in vals)

PROJECTS += [
  dict(
    slug="job-pipeline", group="backend", category="Data engineering", title="Resilient job data pipeline",
    repo=f"{GITHUB}/rotto-backend-task-brinda",
    summary="An incremental crawler that keeps 177.5k live job listings in sync across Reed, LinkedIn and Indeed, without getting blocked.",
    tech=["Python", "curl_cffi", "SQL", "Docker"],
    results=[("177.5k", "live jobs tracked across three boards"),
             ("&lt;1%", "of requests blocked on Reed and LinkedIn"),
             ("$0.03", "per 1,000 pages fetched")],
    visual='''
      <div class="shot light">
        <p class="shot-title">Live jobs by board <span>thousands · 5.8k linked across boards</span></p>
        <div class="bars" style="--max:104">
          <div class="row" data-step="1"><span>Reed</span><div class="track"><i style="--v:104"></i></div><em>104k</em></div>
          <div class="row" data-step="2"><span>LinkedIn</span><div class="track"><i style="--v:66"></i></div><em>66k</em></div>
          <div class="row" data-step="3"><span>Indeed</span><div class="track"><i style="--v:7"></i></div><em>7k</em></div>
        </div>
        <p class="shot-foot" data-step="4"><b>177.5k</b> live · <b>&lt;1%</b> blocked · <b>$0.03</b> per 1,000 pages</p>
      </div>''',
    steps=[
      ("Discover", "Get past search caps",
       "Each board caps results per search (10k on Reed, 1k on LinkedIn), so searches are <b>split by sector, job type, location and date</b> until every slice fits under the cap."),
      ("Fetch", "Look like a real browser",
       "<b>curl_cffi</b> with Chrome TLS impersonation over rotating residential proxies, a new IP per retry and jittered backoff. An empty response counts as a block. Result: <b>under 1% blocked</b> on Reed and LinkedIn."),
      ("Track", "Know when a job really ends",
       "Jobs are inserted, updated by content hash, and <b>only marked removed on evidence</b> (a 404 or an expired flag). Every page commits, so an interrupted crawl keeps its work."),
      ("Dedupe & cost", "Clean data, cheaply",
       "Cross-board duplicates are matched on company, title, city and description, linking <b>5.8k jobs</b>. Using each board's lightest endpoint keeps it at <b>$0.03 per 1,000 pages</b>."),
    ]),
  dict(
    slug="agents", group="ai", category="LLM agents", title="Multi-agent LLM evaluation",
    repo=f"{GITHUB}/agentic-ai",
    summary="A team of four agents around an LLM that execute, verify, diagnose and repair its reasoning, instead of blindly retrying.",
    tech=["Python", "Semantic Kernel", "Gemini 2.5 Flash", "React"],
    results=[("99.5%", "of tasks completed successfully"),
             ("+5.6%", "GSM8K accuracy over a standard retry baseline"),
             ("3", "benchmarks: GSM8K, BoolQ, ARC-Challenge")],
    visual='''
      <div class="shot light">
        <p class="shot-title">One task, four agents <span>orchestrated with Semantic Kernel · Gemini 2.5 Flash</span></p>
        <ol class="ladder">
          <li data-step="1"><code>exec</code>Answers the question and shows its reasoning</li>
          <li data-step="2"><code>verify</code>Independently checks the answer</li>
          <li data-step="3"><code>classify</code>Names the kind of failure</li>
          <li data-step="4"><code>recover</code>Retries with a fix aimed at that failure</li>
        </ol>
        <p class="shot-foot" data-step="4"><b>99.5%</b> tasks completed · <b>+5.6%</b> on GSM8K vs. plain retries</p>
      </div>''',
    steps=[
      ("Execute", "Answer, with the working shown",
       "An executor agent solves the task (math word problems, yes/no reading questions, science reasoning) and returns its <b>full reasoning</b>, not just a final answer."),
      ("Verify", "A second opinion on every answer",
       "A separate verifier agent re-checks the reasoning and the result. Wrong answers are <b>caught before they count</b>, instead of being accepted at face value."),
      ("Classify", "Diagnose, don't just retry",
       "When the verifier rejects an answer, a classifier agent labels <b>what kind of mistake</b> it was, so the next attempt knows what to fix."),
      ("Recover", "Targeted retries that work",
       "A recovery agent retries with guidance aimed at that failure. Across GSM8K, BoolQ and ARC-Challenge: <b>99.5% task success</b> and <b>+5.6% GSM8K accuracy</b> over a standard retry baseline."),
    ]),
  dict(
    slug="balance-alerts", group="backend", category="Full stack · ML", title="Predictive balance alerts",
    repo=f"{GITHUB}/chase-predictive-alerts",
    summary="A FastAPI service and React dashboard that forecast a customer's balance a week ahead and warn them about unusual spending.",
    tech=["FastAPI", "React", "TypeScript", "scikit-learn", "SQLite"],
    results=[("&lt;100 ms", "per prediction through the API"),
             ("99.7%", "forecast accuracy (R² 0.997)"),
             ("210K", "transactions across 1,000 customers")],
    visual='''
      <div class="shot term">
        <div class="term-bar"><span>alerts for one customer</span></div>
        <pre><span data-step="1"><b>$</b> POST /upload-transactions/
<span class="out">210,000 transactions · 1,000 customers</span>
</span><span data-step="2"><b>$</b> forecast --days 7
<span class="out">R² 0.997 · MAE $1,444</span>
</span><span data-step="3"><b>!</b> Unusual water bill    $13,055  <span class="out">anomaly</span>
<b>!</b> Large seasonal expense  $10,809
<b>!</b> High electricity bill  $14,475
</span><span data-step="4"><span class="out">Generated 5 alerts · &lt;100 ms</span>
</span></pre>
      </div>''',
    steps=[
      ("Data", "Three years of realistic history",
       "Generated <b>210K transactions for 1,000 customers</b> over 3+ years, including bills and seasonal spending, and loaded them through a bulk-upload API."),
      ("Forecast", "Know the balance a week ahead",
       "A Random Forest model predicts each customer's <b>7-day balance</b>: R² of <b>0.997</b>, mean error $1,444."),
      ("Detect", "Flag spending that doesn't fit",
       "An Isolation Forest learns each customer's normal pattern and flags outliers, such as an unusually large water bill, at a <b>10.1% flag rate</b>."),
      ("Serve", "A fast API and a real dashboard",
       "A FastAPI + SQLite backend serves predictions in <b>under 100 ms</b>, and a React + TypeScript dashboard turns them into plain-language alerts."),
    ]),
  dict(
    slug="shunya", group="backend", category="IoT · Open source", title="Shunya OS",
    repo=None,
    summary="Backend services for an open-source Linux platform that runs AI on small devices, built with Pune's E-Cell.",
    tech=["Node.js", "Linux", "Embedded systems"],
    results=[("2 mo → 10 days", "to prototype an AI application"),
             ("14 MB", "runtime for offline computer vision"),
             ("Open source", "with Pune's E-Cell")],
    visual='''
      <div class="shot light">
        <p class="shot-title">Time to prototype an AI app <span>on small Linux devices</span></p>
        <div class="bars" style="--max:60">
          <div class="row" data-step="1"><span>Before</span><div class="track"><i style="--v:60"></i></div><em>2 months</em></div>
          <div class="row hi" data-step="4"><span>With Shunya</span><div class="track"><i style="--v:10"></i></div><em>10 days</em></div>
        </div>
        <ol class="ladder" style="margin-top:16px">
          <li data-step="1"><code>provision</code>Register devices on the platform</li>
          <li data-step="2"><code>ingest</code>Collect live telemetry and camera streams</li>
          <li data-step="3"><code>realtime</code>Keep devices and apps talking</li>
        </ol>
        <p class="shot-foot" data-step="4">Offline computer vision in a <b>14 MB</b> runtime</p>
      </div>''',
    steps=[
      ("Provision", "Get devices onto the platform",
       "Wrote the Node.js service that <b>registers and configures each device</b>, so new cameras and sensor boards can join the platform without manual setup."),
      ("Ingest", "Handle messy, real-time data",
       "Built telemetry ingestion for <b>live, unstructured streams</b>, including CCTV feeds, so apps can monitor devices and detect events automatically."),
      ("Connect", "Real-time messaging",
       "Added real-time communication between devices and applications, so an event on one device can <b>trigger action immediately</b>."),
      ("Impact", "From months to days",
       "Teams could run <b>offline computer vision in a 14 MB runtime</b>, and building an AI prototype dropped from <b>2 months to 10 days</b>."),
    ]),
  dict(
    slug="badminton", group="ai", category="Computer vision", title="AI badminton tutor",
    repo=None,
    summary="Upload a match video and get a coach's feedback: player tracking, shot recognition and a map of the court you cover.",
    tech=["Python", "OpenCV", "CNN", "Flask", "React", "Java"],
    results=[("75%", "accuracy identifying play style"),
             ("65%", "accuracy classifying individual shots"),
             ("End to end", "from raw video to heatmaps in the browser")],
    visual='''
      <div class="shot light">
        <p class="shot-title">From match video to feedback</p>
        <ol class="ladder">
          <li data-step="1"><code>track</code>Follow the player in every frame</li>
          <li data-step="2"><code>shots</code>Classify each stroke with a CNN</li>
          <li data-step="3"><code>style</code>Identify the player's style of play</li>
        </ol>
        <div class="heat" data-step="4" aria-label="Example court coverage heatmap">{HEAT}</div>
        <p class="shot-foot" data-step="4">Court coverage heatmap <span class="muted">(illustration)</span></p>
      </div>'''.replace("{HEAT}", _heat()),
    steps=[
      ("Track", "Find the player in every frame",
       "OpenCV follows the player through the match video and records <b>where they stand, frame by frame</b>."),
      ("Classify", "Recognise each shot",
       "A CNN labels every shot the player plays, at <b>65% accuracy</b> on individual shots."),
      ("Profile", "Understand how they play",
       "Shot patterns roll up into a play-style profile, identified with <b>75% accuracy</b>, the kind of read a coach makes from the sidelines."),
      ("Coach", "Show it, don't just say it",
       "A Flask API and React front end turn positions into <b>heatmaps of court coverage</b>, so players can see the gaps in their movement."),
    ]),
  dict(
    slug="trends", group="ai", category="Machine learning", title="Social media trend projection",
    repo=None,
    summary="An analytics platform that predicts which posts will trend, trained on more than a million Reddit posts.",
    tech=["Python", "Flask", "REST APIs", "MySQL", "BERT", "XGBoost"],
    results=[("1M+", "Reddit posts collected and processed"),
             ("0.81", "F1 score from the best model"),
             ("4", "model families compared")],
    visual='''
      <div class="shot light">
        <p class="shot-title">What makes a post trend? <span>1M+ Reddit posts</span></p>
        <ol class="ladder">
          <li data-step="2"><code>words</code>Linguistic features from the text</li>
          <li data-step="2"><code>time</code>When it was posted</li>
          <li data-step="2"><code>early</code>Engagement in the first hours</li>
        </ol>
        <ul class="tags model-tags" data-step="3"><li>CNN</li><li>LSTM</li><li>XGBoost</li><li>BERT</li></ul>
        <p class="shot-foot" data-step="4">Best model: <b>F1 0.81</b> · served through a Flask REST API</p>
      </div>''',
    steps=[
      ("Collect", "A million posts, cleaned",
       "Pulled <b>over 1 million Reddit posts</b> into MySQL and cleaned them into a dataset the models could learn from."),
      ("Features", "Turn posts into signals",
       "Extracted three kinds of signal: <b>what the post says</b>, <b>when it was posted</b>, and <b>how fast it picked up engagement</b>."),
      ("Models", "Compare, don't guess",
       "Trained and compared four model families, <b>CNN, LSTM, XGBoost and BERT</b>, on the same data and split."),
      ("Serve", "Predictions behind an API",
       "The best model reached an <b>F1 score of 0.81</b> and is served through Flask REST APIs that power the analytics platform."),
    ]),
  dict(
    slug="arbiatomic", group="other", category="Blockchain", title="ArbiAtomic &amp; ReRouter",
    repo=None,
    summary="Smart contracts that capture price gaps between crypto exchanges in one all-or-nothing transaction, and route any swap along the cheapest path.",
    tech=["Solidity", "Ethereum", "Graph algorithms", "Flash loans"],
    results=[("60%", "less gas per execution"),
             ("1", "atomic transaction: profit or full revert"),
             ("$0", "upfront capital, via flash loans")],
    visual='''
      <div class="shot dark">
        <p class="shot-title">One transaction, all or nothing</p>
        <ol class="ladder">
          <li data-step="1"><code>spot</code>Same token, two prices on two pools</li>
          <li data-step="2"><code>borrow</code>Flash-loan the funds</li>
          <li data-step="2"><code>trade</code>Buy low on pool A, sell high on pool B</li>
          <li data-step="3"><code>settle</code>Repay; revert everything if no profit</li>
          <li data-step="4"><code>route</code>ReRouter: cheapest multi-hop path</li>
        </ol>
        <div class="bars" style="--max:100" data-step="4">
          <div class="row"><span>Gas before</span><div class="track"><i style="--v:100"></i></div><em>100%</em></div>
          <div class="row hi"><span>Gas after</span><div class="track"><i style="--v:40"></i></div><em>40%</em></div>
        </div>
      </div>''',
    steps=[
      ("Spot", "Find the price gap",
       "The same token often trades at slightly different prices on different automated market makers (AMMs). That gap is the <b>arbitrage opportunity</b>."),
      ("Execute", "Borrow, buy, sell in one go",
       "ArbiAtomic takes a <b>flash loan</b>, buys on the cheaper pool and sells on the pricier one, all inside a <b>single transaction</b>, with no capital of its own."),
      ("Protect", "Never lose money on a trade",
       "If the trade wouldn't be profitable after repaying the loan, the whole transaction <b>reverts</b>, as if it never happened. Zero execution risk."),
      ("Optimise", "Cheaper gas, smarter routes",
       "Packed storage and fewer external calls cut <b>gas by 60%</b>. ReRouter models pools as a <b>weighted graph</b> and finds multi-hop or split paths for the best swap price."),
    ]),
]

# ───────────────────────── Experience ─────────────────────────
# (company, org, role, dates, place, bullets): every point from all résumé versions, word for word
JOBS = [
  ("Holiday Channel", "My Holiday World", "Software Engineer", "May 2026 – Present", "Seattle, WA", [
    "Building a high-throughput, low-latency model hosting and inference platform optimized for a diverse fleet of large language models running on varied hardware, featuring self-healing capabilities and support for multi-tier traffic groups",
  ]),
  ("Speech Production Research Lab", "Syracuse University", "Software Engineer · Machine Learning Engineer", "Jan 2025 – Apr 2026", "Syracuse, NY", [
    "Developed a Python Flask REST API capable of handling 1 million concurrent users with a p99 latency under 1ms using Azure Container Apps with a Load Balancer",
    "Re-engineered an ML pipeline using CNN+BiLSTM improving inference speeds by 85% and reducing costs by 30%",
    "Built audio pipelines with PySpark and Pandas to analyze speech and predict speech scores with F1 score = 0.81",
    "Refactored TypeScript audio pipelines to leverage the browser AudioContext API, reducing cloud egress costs by 40%",
    "Developed ETL pipelines and automated model deployments using Azure pipelines achieving 0% downtime using blue-green CI/CD techniques",
    "Analyzed user data &amp; derived a Hot-Cold-Archive strategy on Azure Blob Storage to reduce audio file storage costs by 75%",
  ]),
  ("UVASKA-ETS", "", "Software Engineer", "Feb 2023 – May 2024", "Bangalore, India", [
    "Implemented WebRPC Channels in Java Spring keeping mean round trip latency under 1ms and increased throughput by 60%",
    "Engineered an API Gateway standardizing communication for 200+ robotic arms",
    "Developed collision avoidance algorithms using Quad Trees reducing robotic arm collisions by 94%",
    "Reduced JVM garbage collection pause times by 19% through lower object allocation rates, reducing jerky robot motion",
    "Built a teach pendant programming interface used by robot operators that reduced path planning time by 40%",
    "Developed Kinematics motion planning library in Python and achieved 0.001mm accuracy on 6-axis robot",
    "Implemented robot simulator using ROS2 and TensorFlow resulting in 73% reduction in hardware failures",
    "Integrated Jacobian Matrix algorithms with quaternions to prevent singularities improving equipment life by 30%",
    "Led the safety software wing of the organization and maintained a track record of 0 safety incidents across 10,000+ production cycles",
  ]),
  ("Bosch Global Software Technologies", "", "Software Engineer Intern · Machine Learning Intern", "Jun 2022 – Nov 2022", "Bangalore, India", [
    "Delivered 55% improvement over traditional rule based fault detection using anomaly detection techniques",
    "Engineered ML models for microcontrollers that inference on RTOS to reduce fault detection time from 400ms to 100ms",
    "Deployed C++ programs for microcontrollers that utilized CAN, UART, SPI, I2C protocols for hardware interfacing",
    "Developed unit tests for JUnit and GTest that caught 12+ pre-release defects before reaching hardware",
  ]),
]

EDUCATION = [
  ("MS, Computer Science", "Syracuse University", "2026", "Algorithms · Machine Learning · Object-Oriented Design · Databases"),
  ("BE, Electrical & Electronics Engineering", "DSCE, Bangalore", "2023", "Embedded Systems · Digital Signal Processing · Data Structures"),
]

# Merged from every résumé version, strongest first
SKILLS = [
  ("Backend &amp; distributed systems", ["Java Spring", "FastAPI", "Flask", "Node.js", "REST APIs (JSON)", "Microservices", "API Gateways", "Kafka", "Redis", "PostgreSQL", "MySQL", "React", "Multithreading", "Concurrency", "Performance Optimization"]),
  ("AI / ML", ["PyTorch", "TensorFlow", "scikit-learn", "LLMs", "LLM Serving", "Vision-Language Models", "LoRA Fine-Tuning", "NLP", "Multi-Agent Orchestration", "LLM Evals", "CUDA", "PySpark"]),
  ("Languages", ["Python", "Java", "C++", "TypeScript", "JavaScript", "SQL"]),
  ("Cloud &amp; DevOps", ["AWS (EC2, S3, Lambda, IAM)", "Azure", "Docker", "CI/CD", "GitHub Actions", "Git", "Linux", "ETL Pipelines", "Testing"]),
]

AWARDS = [
  "Best Paper Award, IOP-ICISPES 2023: IoT-based power monitoring",
  "Secured sponsorships for the SAE Aero Design team",
  "Guardians of Dreams: college admissions support for 28 students",
]

# ───────────────────────── Page shell ─────────────────────────
NAV = [("index.html", "Home"), ("work.html", "Work"), ("experience.html", "Experience"), ("about.html", "About")]

import hashlib
ASSET_V = hashlib.md5(open("styles.css","rb").read() + open("script.js","rb").read()).hexdigest()[:8]

def page(file, title, body, active, desc, depth=0):
    P = "../" * depth
    on = ' class="on" aria-current="page"'
    nav = "".join(
        f'<a href="{P}{href}"{on if href == active else ""}>{label}</a>'
        for href, label in NAV)
    full_title = "Brinda Shyama Sundar · Software Engineer" if title is None else f"{title} · Brinda Shyama Sundar"
    html = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{full_title}</title>
  <meta name="description" content="{escape(desc)}">
  <meta property="og:title" content="{full_title}">
  <meta property="og:description" content="{escape(desc)}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Brinda Shyama Sundar">
  <meta name="twitter:card" content="summary">
  <link rel="icon" href="{P}favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{P}styles.css?v={ASSET_V}">
</head>
<body>
<header class="nav">
  <div class="wrap nav-inner">
    <a class="brand" href="{P}index.html">Brinda Shyama Sundar</a>
    <nav>
      {nav}
      <a class="nav-cta" href="{LINKEDIN}">Contact</a>
    </nav>
  </div>
</header>
<main>
{body.replace("{P}", P)}
</main>
<footer class="wrap footer">
  <p>© <span id="y">2026</span> Brinda Shyama Sundar</p>
  <p class="foot-links"><a href="{LINKEDIN}">LinkedIn</a><a href="{GITHUB}">GitHub</a></p>
</footer>
<script src="{P}script.js?v={ASSET_V}" defer></script>
</body>
</html>
'''
    out = ROOT / file
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    print("wrote", file)

def tags(items):
    return '<ul class="tags">' + "".join(f"<li>{escape(t)}</li>" for t in items) + "</ul>"

def tile(p, i):
    best = p["results"][0]
    return f'''
      <a class="tile" href="{{P}}projects/{p["slug"]}.html">
        <div class="tile-pic"><div class="tile-shot">{p["visual"]}</div></div>
        <div class="tile-body">
          <p class="eyebrow">{i:02d} · {p["category"]}</p>
          <h3>{p["title"]}</h3>
          <p>{p["summary"]}</p>
          <p class="tile-foot"><span><b>{best[0]}</b> {best[1]}</span><span class="arrow">Read more →</span></p>
        </div>
      </a>'''

def proj_row(p, i):
    best = p["results"][0]
    href = "{P}projects/" + p["slug"] + ".html"
    badge = '<span class="badge">Open source</span>' if p.get("repo") else ""
    tag, attr = "a", f' href="{href}"'
    go = '<span class="proj-go" aria-hidden="true">→</span>'
    return f'''
      <{tag} class="proj" data-group="{p.get("group", "")}"{attr}>
        <span class="proj-no">{i:02d}</span>
        <div class="proj-main">
          <p class="proj-cat">{p["category"]}{badge}</p>
          <h3>{p["title"]}</h3>
          <p>{p["summary"]}</p>
          {tags(p["tech"])}
        </div>
        <div class="proj-metric"><b>{best[0]}</b><span>{best[1]}</span></div>
        {go}
      </{tag}>'''

def cta():
    return f'''
  <section class="wrap cta-band">
    <div>
      <h2>Let's build something fast.</h2>
      <p>Open to Software and AI Engineering roles. Based in Seattle, open to hybrid or relocation.</p>
    </div>
    <div class="actions">
      <a class="btn primary" href="{LINKEDIN}">Message me on LinkedIn</a>
      <a class="btn" href="{GITHUB}">GitHub</a>
    </div>
  </section>'''

# ───────────────────────── Home ─────────────────────────
BY_SLUG = {p["slug"]: (i + 1, p) for i, p in enumerate(PROJECTS)}
import os
resume_link = '<a href="resume.pdf">Résumé (PDF) ↗</a>' if os.path.exists("resume.pdf") else ""
featured = "".join(proj_row(p, n) for n, p in (BY_SLUG[s] for s in ("redis", "kafka", "tinyserve")))
featured += proj_row(BY_SLUG["agents"][1], BY_SLUG["agents"][0])
home = f'''
  <section class="wrap hero">
    <div class="hero-text">
      <p class="eyebrow-line"><b>Software Engineer</b> at Holiday Channel · Seattle</p>
      <h1>Hi, I'm Brinda.<br><span>I build fast, reliable systems.</span></h1>
      <p class="lede">Software engineer building scalable backend and distributed systems: APIs that serve a million users in under a millisecond, zero-downtime cloud deployments, and LLM serving that runs 17× faster. I learn systems by rebuilding them from scratch: Redis, Kafka, even a Unix shell.</p>
      <div class="actions">
        <a class="btn primary" href="work.html">See my work</a>
        <a class="btn" href="experience.html">Experience</a>
      </div>
      <p class="hero-links">{resume_link}<a href="{GITHUB}">GitHub ↗</a><a href="{LINKEDIN}">LinkedIn ↗</a></p>
      <p class="status"><span class="dot"></span>Open to Software / AI Engineering roles · Seattle, hybrid or relocation</p>
    </div>
    <div class="photo">
      <img src="img/me.jpg" alt="Portrait of Brinda Shyama Sundar" width="640" height="800" onerror="this.parentNode.classList.add('empty');this.remove()">
      <span class="initials" aria-hidden="true">BS</span>
    </div>
  </section>

  <section class="wrap" aria-label="Highlights">
    <dl class="impact">
      <div><dt>1M</dt><dd>concurrent users on my REST API<small>Syracuse University · Azure</small></dd></div>
      <div><dt>&lt;1 ms</dt><dd>p99 latency at that load<small>Flask · Container Apps</small></dd></div>
      <div><dt>75%</dt><dd>lower cloud storage cost<small>Hot / cool / archive tiering</small></dd></div>
      <div><dt>17×</dt><dd>higher LLM serving throughput<small>tinyserve · PyTorch</small></dd></div>
    </dl>
  </section>

  <section class="wrap block">
    <div class="block-head">
      <h2>Featured projects</h2>
      <a class="link" href="work.html">All projects →</a>
    </div>
    <div class="projs">{featured}
    </div>
  </section>
{cta()}'''
page("index.html", None, home, "index.html",
     "Brinda Shyama Sundar, software engineer in Seattle working on LLM inference, GPU kernels and backend systems.")

# ───────────────────────── Work ─────────────────────────
ALL = PROJECTS
rows = "".join(proj_row(p, n + 1) for n, p in enumerate(ALL))
FILTERS = [("all", "All"), ("backend", "Backend & systems"), ("ai", "AI & ML"), ("other", "Other")]
def count(g): return len(ALL) if g == "all" else sum(p.get("group") == g for p in ALL)
chips = "".join(
    f'<button type="button" class="chip" data-filter="{g}" aria-pressed="{"true" if g == "all" else "false"}">{label}<span>{count(g)}</span></button>'
    for g, label in FILTERS)
work = f'''
  <section class="wrap page-head">
    <p class="eyebrow">Work</p>
    <h1>Projects</h1>
    <p class="lede">All {len(ALL)} projects in one place. Open any of them for a step-by-step walkthrough of how it works and what it achieved.</p>
  </section>
  <section class="wrap" data-filters>
    <div class="chips" role="group" aria-label="Filter projects">{chips}</div>
    <div class="projs">{rows}
    </div>
  </section>'''
page("work.html", "Work", work, "work.html", "Projects by Brinda Shyama Sundar: backend systems, LLM serving, CUDA kernels and more.")

# ───────────────────────── Project pages ─────────────────────────
for i, p in enumerate(PROJECTS):
    prev_p = PROJECTS[i - 1]
    next_p = PROJECTS[(i + 1) % len(PROJECTS)]
    results = "".join(f'<div><b>{v}</b><span>{l}</span></div>' for v, l in p["results"])
    gh_btn = f'<a class="btn primary" href="{p["repo"]}">View code on GitHub ↗</a>' if p.get("repo") else ""
    steps = "".join(f'''
          <li>
            <button type="button" class="step-btn" aria-expanded="{"true" if n == 0 else "false"}">
              <span class="step-no">{n + 1}</span><span class="step-label">{label}</span>
            </button>
            <div class="step-body"><h3>{head}</h3><p>{text}</p></div>
          </li>''' for n, (label, head, text) in enumerate(p["steps"]))
    body = f'''
  <section class="wrap page-head project-head">
    <p class="crumbs"><a href="{{P}}work.html">Work</a> / {p["title"]}</p>
    <p class="eyebrow">{i + 1:02d} · {p["category"]}</p>
    <h1>{p["title"]}</h1>
    <p class="lede">{p["summary"]}</p>
    <div class="head-row">{tags(p["tech"])}{gh_btn}</div>
  </section>

  <section class="wrap results">{results}</section>

  <section class="wrap block walkthrough" data-walkthrough>
    <div class="block-head">
      <h2>How it works</h2>
      <p class="hint">Step <span data-current>1</span> of {len(p["steps"])}</p>
    </div>
    <div class="walk">
      <div class="walk-pic">{p["visual"]}</div>
      <div class="walk-steps">
        <ol class="step-list">{steps}
        </ol>
        <div class="walk-nav">
          <button type="button" class="btn" data-prev>← Back</button>
          <button type="button" class="btn primary" data-next>Next step →</button>
        </div>
      </div>
    </div>
  </section>

{p.get("extra", "")}
  <nav class="wrap pager" aria-label="More projects">
    <a href="{prev_p["slug"]}.html"><span>← Previous</span><b>{prev_p["title"]}</b></a>
    <a href="{next_p["slug"]}.html" class="next"><span>Next →</span><b>{next_p["title"]}</b></a>
  </nav>'''
    page(f"projects/{p['slug']}.html", p["title"], body, "work.html", p["summary"], depth=1)

# ───────────────────────── Experience ─────────────────────────
def job_card(co, org, role, date, place, bullets):
    return f'''
      <article class="job">
        <div class="job-side"><p class="date">{date}</p><p class="place">{place}</p></div>
        <div class="job-main">
          <h3>{co}{f' <span>· {org}</span>' if org else ''}</h3>
          <p class="role">{role}</p>
          <ul>{"".join(f"<li>{x}</li>" for x in bullets)}</ul>
        </div>
      </article>'''
jobs = "".join(job_card(*j) for j in JOBS)
skill_rows = "".join(f'''
      <div class="skill-row"><h3>{k}</h3>{tags(v)}</div>''' for k, v in SKILLS)
edu = "".join(f'''
      <article class="edu-card"><p class="eyebrow">{year}</p><h3>{deg}</h3><p class="role">{school}</p><p class="muted">{course}</p></article>'''
      for deg, school, year, course in EDUCATION)
exp = f'''
  <section class="wrap page-head">
    <p class="eyebrow">Experience</p>
    <h1>Where I've worked</h1>
    <p class="lede">LLM infrastructure, high-scale APIs, ML pipelines and robotics software.</p>
  </section>
  <section class="wrap jobs">{jobs}
  </section>
  <section class="wrap block">
    <div class="block-head"><h2>Skills</h2></div>
    <div class="skill-rows">{skill_rows}
    </div>
  </section>
  <section class="wrap block">
    <div class="block-head"><h2>Education</h2></div>
    <div class="edu-grid">{edu}
    </div>
  </section>'''
page("experience.html", "Experience", exp, "experience.html", "Experience of Brinda Shyama Sundar: Holiday Channel, Syracuse University, UVASKA-ETS, Bosch.")

# ───────────────────────── About ─────────────────────────
BRING = [
  ("I make things fast, and prove it.",
   "Under 1 ms p99 at 1M concurrent users. 85% faster inference. CUDA kernels at 94% of cuBLAS. I benchmark before and after, so the improvement is real."),
  ("I build systems people can trust.",
   "Zero safety incidents across 10,000+ robot cycles. Deployment pipelines with approval gates, automatic rollback and audit trails."),
  ("I work across the whole stack.",
   "From microcontrollers and C++ to Java services, cloud infrastructure, LLM agents and GPU kernels. I'm comfortable wherever the problem actually is."),
  ("I build for the people using it.",
   "I built a teach-pendant programming interface for robot operators, and their path-planning time dropped 40%."),
]
skills = "".join(f'<div><dt>{k}</dt><dd>{", ".join(v)}</dd></div>' for k, v in SKILLS)
awards = "".join(f"<li>{a}</li>" for a in AWARDS)
bring = "".join(f'<div class="bring-card"><h3>{h}</h3><p>{t}</p></div>' for h, t in BRING)
resume_btn = '<a class="btn" href="resume.pdf">Résumé (PDF)</a>' if os.path.exists("resume.pdf") else ""
about = f'''
  <section class="wrap page-head">
    <p class="eyebrow">About</p>
    <h1>From robot arms to LLM serving.</h1>
    <p class="tagline">Same instinct, bigger systems: find where the time goes, and make it reliable.</p>
  </section>
  <section class="wrap about-grid">
    <div class="about-text">
      <p>I started in electrical engineering, writing firmware and kinematics for six-axis robot arms. There, a slow garbage collector doesn't show up in a dashboard. It shows up as an arm that jolts. That's where I learned to care about latency, and that software controlling the real world has to be right, not "mostly right."</p>
      <figure class="arm-demo" data-arm>
        <div class="arm-top">
          <span class="arm-title">Same arm, same path</span>
          <button type="button" class="arm-toggle" aria-pressed="true">GC pauses: <b>ON</b></button>
        </div>
        <svg viewBox="0 0 360 200" role="img" aria-label="Animated robot arm. With garbage-collection pauses on, it freezes and then jumps; with them off, it moves smoothly.">
          <polyline class="arm-trail" points=""/>
          <line class="arm-floor" x1="30" y1="186" x2="330" y2="186"/>
          <rect class="arm-base" x="160" y="174" width="40" height="12" rx="3"/>
          <line class="arm-l1" x1="180" y1="174" x2="180" y2="100"/>
          <line class="arm-l2" x1="180" y1="100" x2="230" y2="60"/>
          <circle class="arm-j" cx="180" cy="174" r="7"/>
          <circle class="arm-j arm-j1" cx="180" cy="100" r="6"/>
          <circle class="arm-tip" cx="230" cy="60" r="5"/>
        </svg>
        <figcaption><span class="arm-status">Running</span><span class="arm-note">Illustration: pauses are exaggerated so you can see them.</span></figcaption>
      </figure>
      <p>My master's at Syracuse pulled me into backend, cloud and machine learning. Today I work where they meet: serving large language models across varied hardware, and making them fast and dependable.</p>
      <p>Outside work, I build things from scratch, like a Redis-compatible database, a Kafka-compatible broker, a Unix shell and CUDA kernels, because rebuilding something is the fastest way I know to understand it. That habit shows up in my day job: when something is slow or flaky, I don't guess. I measure, find the bottleneck and fix the cause.</p>

      <h2 class="mini-h">What I bring to a team</h2>
      <div class="bring-cards">{bring}</div>

      <h2 class="mini-h">What I'm looking for</h2>
      <p class="looking">Software, AI/ML or infrastructure roles where performance and reliability matter. Based in Seattle, open to hybrid or relocation.</p>

      <div class="actions"><a class="btn primary" href="{LINKEDIN}">LinkedIn</a><a class="btn" href="{GITHUB}">GitHub</a>{resume_btn}</div>
    </div>
    <div>
      <h2 class="mini-h">Recognition</h2>
      <ul class="awards">{awards}</ul>
      <h2 class="mini-h">Skills</h2>
      <dl class="facts">{skills}</dl>
    </div>
  </section>'''
page("about.html", "About", about, "about.html", "About Brinda Shyama Sundar, software engineer in Seattle.")
