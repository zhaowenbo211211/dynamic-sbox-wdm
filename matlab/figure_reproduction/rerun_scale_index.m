%  rerun_scale_index.m — regenerate the two Scale-index figures.
% Mirrors scale_index/test_modification_quantume_4_64bits.m (single improved
% map, 3 channels) and scale_index/test_quantum_4_64bits.m (4-map comparison).
% Parameters copied verbatim from the legacy drivers.
function rerun_scale_index(rootDir)
if nargin < 1, rootDir = fileparts(mfilename('fullpath')); end
addpath(fullfile(rootDir, 'scale_index'));
outDir = fullfile(rootDir, 'outputs', 'scale_index');
if ~exist(outDir, 'dir'), mkdir(outDir); end
pp = 4:2:64;

%% (a) improved digital quantum chaotic map, x/y/z channels
seq_length = 30000;
x = 0.135234552345235532456546645;
y = 0.240452544444784545252235555;
z = 0.530224454366456465363445245;
r = 0.001;
S_index = zeros(3, numel(pp));
for i = 1:numel(pp)
    Seq = seq_modifa_quantum_chaotic_map_shift(x, y, z, r, pp(i), seq_length, 1);
    for j = 1:3
        S_index(j, i) = haar_scaleindex(Seq{j}, 2, 20, 50);
    end
end
save(fullfile(outDir, 'scale_index_modification_4_64bit.mat'), 'pp', 'S_index', '-v7');

%% (b) four-map comparison
seq_length = 50000;
S_cmp = zeros(4, numel(pp));
% original digital quantum chaotic map
xq = 0.135121121451234543673231238991254;
yq = 0.024012213121123423535634234556655;
zq = 0.153012331921112234234555223445455;
beta = 6.164868273656858473757377573337;
rq = 3.99;
for i = 1:numel(pp)
    seq = seq_quantum_f_dis(xq, yq, zq, rq, beta, seq_length, pp(i));
    S_cmp(1, i) = haar_scaleindex(seq, 2, 20, 50);
end
% logistic
aL = 3.8123235543636346666366356322345;
xL = 0.3412345617635636536563636363568;
for i = 1:numel(pp)
    seq = seq_logistic_dis(xL, aL, seq_length, pp(i));
    S_cmp(2, i) = haar_scaleindex(seq, 2, 20, 50);
end
% henon
aH = 1.35; bH = 0.3;
xH = 0.534243234; yH = 0.613242411;
for i = 1:numel(pp)
    seq = seq_henon_map_dis(xH, yH, aH, bH, seq_length, pp(i));
    S_cmp(3, i) = haar_scaleindex(seq, 2, 20, 50);
end
% improved map
xm = 0.13512112145123454367323123899125;
ym = 0.24012213121123423535634234556655;
zm = 0.53012331921112234234555223445455;
rm = 0.019933453234242823567882334455551;
for i = 1:numel(pp)
    Seq = seq_modifa_quantum_chaotic_map_shift(xm, ym, zm, rm, pp(i), seq_length, 1);
    S_cmp(4, i) = haar_scaleindex(Seq{1}, 2, 20, 50);
end
save(fullfile(outDir, 'scale_index_cmp_4_64.mat'), 'pp', 'S_cmp', '-v7');

%% figures
h1 = figure('Visible', 'off');
plot(pp, S_index(1, :), 'o-r', pp, S_index(2, :), 's-g', pp, S_index(3, :), 'h-b');
axis([4 64 0.5 1]);
xlabel('bits'); ylabel('scale index'); legend('x', 'y', 'z');
saveas(h1, fullfile(outDir, 'scale_index_modification_4_64bit.pdf'));
close(h1);

h2 = figure('Visible', 'off');
plot(pp, S_cmp(1, :), 'x-r', pp, S_cmp(2, :), 'd-b', pp, S_cmp(3, :), 'p-g', pp, S_cmp(4, :), 'h-r');
axis([4 64 0 1]);
xlabel('bits'); ylabel('scale index');
legend('Digital Quantum chaotic map', 'Digital Logistic map', 'Digital Henon map', 'Digital improved Quantum chaotic map');
saveas(h2, fullfile(outDir, 'scale_index_cmp_4_64.pdf'));
close(h2);

fprintf('rerun_scale_index done: improved mean %.4f (x) %.4f (y) %.4f (z); cmp last-row mean %.4f\n', ...
    mean(S_index(1, :)), mean(S_index(2, :)), mean(S_index(3, :)), mean(S_cmp(4, :)));
end
