%  rerun_fuzzy_entropy.m — regenerate fig:Fe_values data.
% Mirrors fuzzy_entropy/test_fuzz_en.m blocks (quantum / logistic / henon /
% improved map), m=2, k=0.2, seq_length=2424, p=4:2:64.
function rerun_fuzzy_entropy(rootDir)
if nargin < 1, rootDir = fileparts(mfilename('fullpath')); end
addpath(fullfile(rootDir, 'fuzzy_entropy'));
outDir = fullfile(rootDir, 'outputs', 'fuzzy_entropy');
if ~exist(outDir, 'dir'), mkdir(outDir); end
pp = 4:2:64;
m0 = 2; k = 0.2;
seq_length = 2424;
FE = zeros(4, numel(pp));

% original digital quantum chaotic map
xq = 0.135121121451234543673231238991254;
yq = 0.024012213121123423535634234556655;
zq = 0.153012331921112234234555223445455;
rq = 3.99; beta = 6.164868273656858473757377573337;
for i = 1:numel(pp)
    seq = seq_quantum_f_dis(xq, yq, zq, rq, beta, seq_length, pp(i));
    FE(1, i) = Fuzz_En(seq, m0, k);
end
% logistic
aL = 3.8123235543636346666366356322345;
xL = 0.3412345617635636536563636363568;
for i = 1:numel(pp)
    seq = seq_logistic_dis(xL, aL, seq_length, pp(i));
    FE(2, i) = Fuzz_En(seq, m0, k);
end
% henon
aH = 1.35; bH = 0.3;
xH = 0.534243234; yH = 0.613242411;
for i = 1:numel(pp)
    seq = seq_henon_map_dis(xH, yH, aH, bH, seq_length, pp(i));
    FE(3, i) = Fuzz_En(seq, m0, k);
end
% improved digital quantum chaotic map
xm = 0.13512112145123454367323123899125;
ym = 0.24012213121123423535634234556655;
zm = 0.53012331921112234234555223445455;
rm = 0.019933453234242823567882334455551;
for i = 1:numel(pp)
    Seq = seq_modifa_quantum_chaotic_map_shift(xm, ym, zm, rm, pp(i), seq_length, 1);
    FE(4, i) = Fuzz_En(Seq{1}, m0, k);
end

save(fullfile(outDir, 'fe_different_chaotic_sequences.mat'), 'pp', 'FE', '-v7');
h = figure('Visible', 'off');
plot(pp, FE(1, :), 'x-r', pp, FE(2, :), 'd-b', pp, FE(3, :), 'p-g', pp, FE(4, :), 'h-r');
xlabel('bits'); ylabel('FE');
legend('Digital Quantum chaotic map', 'Digital Logistic map', 'Digital Henon map', 'Digital Modification of Quantum chaotic map');
saveas(h, fullfile(outDir, 'fe_different_chaotic_sequences.pdf'));
close(h);
fprintf('rerun_fuzzy_entropy done: means Q=%.4f L=%.4f H=%.4f M=%.4f\n', ...
    mean(FE(1, :)), mean(FE(2, :)), mean(FE(3, :)), mean(FE(4, :)));
end
