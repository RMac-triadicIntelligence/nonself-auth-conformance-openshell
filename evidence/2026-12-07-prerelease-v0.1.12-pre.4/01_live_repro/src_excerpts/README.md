# Source excerpts

From a blob-less clone of https://github.com/ai-openshell/openshell (in `../pre4`, not packaged).

- `supersede_fn_v0.1.11.rs`: `crates/openshell-server/src/grpc/policy.rs` lines 1363–1431 at tag v0.1.11 (`2b03ec2`).
- `supersede_fn_v0.1.12-pre.4.rs`: same function, lines 1363–1431 at tag v0.1.12-pre.4 (`46b354ed956a3c3cbcfc3834f729a0e47af58d15`).

Both files have sha256 `f34276066972b4dd41d08ccd3cbbcff7a1df841a25843a0b98cc121bc1902b22`: the supersede function is byte-identical.
The only change to policy.rs between the two tags is in `resolve_sandbox_by_name_for_principal` (new `Principal::Discovery` / `Principal::SupervisorRegistration` arms).
sqlite `put_draft_chunk` is also byte-identical (v0.1.11 lines 1854–1891, pre.4 lines 1916–1953, sha256 `16e00624…4074`).
