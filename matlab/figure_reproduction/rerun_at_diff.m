%  rerun_at_diff.m — regenerate fig:Difference-distribution (a):
% difference distribution of the improved map at 16-bit precision, 255 bins,
% r = 0.1:0.11:0.99. Mirrors difference_distribution/test_p_diff_modification_quantum.m
% (16-bit block). REDUCED scope (): seq_length = 2e5 instead of the
% legacy 1e6 — per-iteration cost of the legacy bit-array map emulation makes
% the full 1e6 x 9 rerun disproportionate; the authoritative dataset of the
% published figure is outputs/fig_data/at-diff_16bit_approving_255d.mat
% (extracted from the .fig). This run is a shape/diagnostic verification.
function rerun_at_diff(rootDir)
if nargin < 1, rootDir = fileparts(mfilename('fullpath')); end
addpath(fullfile(rootDir, 'difference_distribution'));
outDir = fullfile(rootDir, 'outputs', 'at_diff');
if ~exist(outDir, 'dir'), mkdir(outDir); end

x = 0.135234552345235532456546645;
y = 0.240452544444784545252235555;
z = 0.530224454366456465363445245;
seq_length = 200000;
len = 255;
bit_length = 16;
rr = 0.1:0.11:0.99;

D = zeros(numel(rr), len);   % normalized difference distributions
xx = init_k(0.0, 1.0, len);
for t = 1:numel(rr)
    Seq = seq_modifa_quantum_chaotic_map_shift(x, y, z, rr(t), bit_length, seq_length, 1);
    seq = Seq{1};
    [xx, seq_prob_inter, ~] = prob_dis(seq, 0.0, 1.0, len);
    D(t, :) = seq_prob_inter;
    fprintf('  r=%.2f done (sum=%.4g)\n', rr(t), sum(seq_prob_inter));
end
save(fullfile(outDir, 'at_diff_16bit_255d.mat'), 'rr', 'xx', 'D', '-v7');
h = figure('Visible', 'off');
plot(xx, D);
xlabel('d'); ylabel('P');
legend(arrayfun(@(r) sprintf('r=%0.2f', r), rr, 'UniformOutput', false));
saveas(h, fullfile(outDir, 'at_diff_16bit_255d.pdf'));
close(h);
fprintf('rerun_at_diff done\n');
end
