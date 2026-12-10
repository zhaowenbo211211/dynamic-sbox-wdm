function test_matlab_generators()
% Smoke test for the MATLAB dataset generators in the release package.
% Runs each generator on a small/quick grid and checks output shapes and
% finite values. Exits nonzero (error) on any failure.
here = fileparts(mfilename('fullpath'));
root = fileparts(here);
mlDir = fullfile(root, 'matlab');
addpath(mlDir);
addpath(fullfile(mlDir, 'figure_reproduction'));
fprintf('=== MATLAB generator smoke test ===\n');

% 1. Full-pool metric engine on 50 S-Boxes
s1 = compute_fullpool_metrics(50);
assert(s1.n == 50 && all(isfinite([s1.nl_mean s1.bicnl_mean s1.sac_mean s1.bicsac_mean])));
fprintf('  compute_fullpool_metrics(50): PASS\n');

% 2. Continuous reference core QR spectrum (via +chaos.dynamics)
spec = chaos.dynamics.mapLyapunovSpectrum(0.3, [0.1512112145 0.4012213121 0.9012331921], 200, 2000);
assert(numel(spec) == 4 && all(isfinite(spec)));
fprintf('  mapLyapunovSpectrum: PASS (lambda1=%.4f log2)\n', spec(1));

% 3. Legacy Haar scale index on a short digital logistic sequence
addpath(fullfile(mlDir, 'figure_reproduction', 'scale_index'));
seq = seq_logistic_dis(0.3412345617635636536563636363568, ...
    3.8123235543636346666366356322345, 20000, 16);
[si, ok] = haar_scaleindex(seq, 2, 20, 50);
assert(ok == 1 && isfinite(si) && si >= 0 && si <= 1);
fprintf('  haar_scaleindex: PASS (scale_index=%.4f)\n', si);

% 4. Fuzzy entropy on a short improved-map sequence
addpath(fullfile(mlDir, 'figure_reproduction', 'fuzzy_entropy'));
Seq = seq_modifa_quantum_chaotic_map_shift(0.1352345523452355, 0.2404525444447845, ...
    0.5302244543664565, 0.3353345323424282, 16, 1000, 1);
fe = Fuzz_En(Seq{1}, 2, 0.2);
assert(isfinite(fe) && fe > 0);
fprintf('  Fuzz_En: PASS (FE=%.4f)\n', fe);

% 5. Difference distribution + SAD on a short sequence
addpath(fullfile(mlDir, 'figure_reproduction', 'difference_distribution'));
[xx, dp, ~] = prob_dis(Seq{1}, 0.0, 1.0, 255);
assert(abs(sum(dp) - 1) < 1e-12 && numel(xx) == 255);
x = 0.135234552345235532456546645;
Seq2 = seq_modifa_quantum_chaotic_map_shift(x + 1/2^16, 0.240452544444784545252235555, ...
    0.530224454366456465363445245, 0.812344324, 16, 1000, 1);
sad = sum(abs(Seq{1} - Seq2{1})) / 1000;
assert(isfinite(sad) && sad > 0 && sad < 1);
fprintf('  prob_dis + SAD: PASS (SAD=%.4f)\n', sad);

% 6. Legacy .fig data extraction
extract_fig_data(fullfile(mlDir, 'figure_reproduction'));
s = load(fullfile(mlDir, 'figure_reproduction', 'outputs', 'fig_data', 'lyp_wolf2.mat'));
assert(numel(s.series) >= 3);
fprintf('  extract_fig_data: PASS (%d series)\n', numel(s.series));

fprintf('=== ALL MATLAB SMOKE TESTS PASSED ===\n');
end
