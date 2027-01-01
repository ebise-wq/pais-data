"""Labels for the sampled papers (read 2027-01-01 by an AI model: title, post-mortem sentences, and the abstract where those left doubt).
Writes papers_labelled_2027-01-01.csv from cache/sample.json.  1 = original study of brain tissue from people with the disease, .5 = unclear, 0 = not.
"""
import csv, json, os
H = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(os.path.join(H, "cache", "sample.json")))
YES = """1 2 23 | 35 36 37 38 39 41 42 45 47 52 53 54 55 56 58 60 62 64 | 65 67 72 75 78 81 88 90 92 | 97 101 102 103 104 108 110 111 115 117 118 120 123 124
125 126 127 128 134 136 137 139 140 141 143 146 148 149 150 151 152 153 | 156 163 165 167 168 170 171 172 173 177 178 180 181 182 183 184 | 187 198 203 204 210
215 217 218 219 220 221 222 223 227 228 230 234 236 237 241 242 | 247 248 250 251 253 254 256 258 263 264 271 273 274 | 275 280 282 283 284 286 288 289 291 292 293 294 296 297 300 302
305 306 310 311 312 313 315 319 320 326 327 333 | 337 345 359 361 363 364 365 | 367 371 380 381 383 387 391 392 395 399 400 402 403 404 405
412 413 414 415 416 417 418 419 420 422 423 424 427 429 430 431 432 433 437 438 439 440 441 | 442 443 444 446 447 448 449 451 452 454 455 456 457 458 459 460 461 462 464 466 467 469 471"""
UNCLEAR = "71 85 116 205 232 362 384 421 428 436 445 468"
y, u = {int(x) for x in YES.replace("|", " ").split()}, {int(x) for x in UNCLEAR.split()}; assert not y & u and len(S) == 472
with open(os.path.join(H, "papers_labelled_2027-01-01.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["disease", "pmid", "year", "title", "counts"])
    for i, s in enumerate(S): w.writerow([s["disease"], s["pmid"], s["year"], s["title"], 1 if i in y else .5 if i in u else 0])
