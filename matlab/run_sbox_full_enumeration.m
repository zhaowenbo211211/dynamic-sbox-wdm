function run_sbox_full_enumeration()
% : full gen-list enumeration for the S-Box count reproducibility audit.
% Runs all 255 x 128 = 32,640 (First, Gen) candidates with the exact audited
% protocol (per-candidate stream-cursor reset, maxDef=10, swapTimes=2,
% maxAttempts=200), WITHOUT the keep truncation; then dedups across candidates
% (256-entry equality) and reports the measured acceptance rate.
%
% Artifacts (new files only; no existing .m modified):
%   results/sbox-full-enumeration-16bit/<timestamp>/sbox_full_enumeration_16bit.mat
%   .../sbox_full_enumeration_16bit_dedup.mat
%   .../run.log
root = fileparts(mfilename('fullpath'));

% --- fixture stream (identical to run_sbox_batch.m sboxBatchConfig) ---
params = struct('r', 0.3353345323424282356788233445555, ...
    'initial', [0.1233445235248502828958285828512 ...
                0.2837749944432424234098572521321 ...
                0.3588488822858238582854828582821], ...
    'burnIn', 1000, 'mode', 'historical-shift');
cfg = struct('bits', 16, 'r', params.r, 'initial', params.initial, ...
    'burnIn', 1000, 'mode', 'historical-shift');
prng = chaos.prng.HistoricalPrng(chaos.core.Sequence(cfg), 'historical-16bit');
stream = prng.next(52801);

sboxCfg = struct('mode', 'gen-list', 'maxDef', 10, 'swapTimes', 2, ...
    'maxAttempts', 200, 'keep', 100000);   % keep above 32640 => no truncation

fprintf('[] full enumeration start: %s\n', datestr(now));
t0 = tic;
built = chaos.sbox.buildSboxes(stream, sboxCfg);
elapsed = toc(t0);

N = numel(built.sboxList);
M = zeros(N, 256, 'uint8');
for i = 1:N
    M(i, :) = uint8(built.sboxList{i});
end
[Muniq, iaFirst] = unique(M, 'rows', 'stable');   % acceptance-order dedup
nUnique = size(Muniq, 1);
d = built.diagnostics;
acceptance = d.kept / d.totalAttempts;

fprintf('[] candidates: %d visited / %d total\n', d.candidatesVisited, d.totalCandidates);
fprintf('[] delivered (kept): %d\n', d.kept);
fprintf('[] unique after cross-candidate dedup: %d\n', nUnique);
fprintf('[] total attempts: %d, acceptance rate: %.4f (%.2f%%)\n', ...
    d.totalAttempts, acceptance, 100*acceptance);
fprintf('[] elapsed: %.1f s\n', elapsed);
fprintf('[] work count cross-check: 25352 vs measured unique %d\n', nUnique);

outdir = fullfile(root, 'results', 'sbox-full-enumeration-16bit', datestr(now, 'yyyymmdd_HHMMSS_FFF'));
mkdir(outdir);
save(fullfile(outdir, 'sbox_full_enumeration_16bit.mat'), 'built', 'M', '-v7');
uniqList = built.sboxList(iaFirst);
save(fullfile(outdir, 'sbox_full_enumeration_16bit_dedup.mat'), 'uniqList', 'Muniq', '-v7');
fid = fopen(fullfile(outdir, 'run.log'), 'w');
fprintf(fid, ' full enumeration\nstart: %s\nelapsed_s: %.1f\n', datestr(now), elapsed);
fprintf(fid, 'candidatesVisited: %d\ntotalCandidates: %d\nkept: %d\nunique: %d\n', ...
    d.candidatesVisited, d.totalCandidates, d.kept, nUnique);
fprintf(fid, 'totalAttempts: %d\nacceptanceRate: %.6f\nswapTimes: %d\nmaxDef: %d\nmaxAttempts: %d\n', ...
    d.totalAttempts, acceptance, d.swapTimes, d.maxDef, d.maxAttempts);
fprintf(fid, 'expectedCount: 25352\nmeasuredUnique: %d\nmatch: %d\n', nUnique, nUnique == 25352);
fclose(fid);
fprintf('[] artifacts written to %s\n', outdir);
end
