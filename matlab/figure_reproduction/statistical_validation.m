%  statistical_validation.m — x-marginal invariant measure over
% r in (0,1) and KL divergence vs uniform for fig:statistical_validation
% (Density_Heatmap + KL_Divergence). Iterates the continuous
% reference core (chaos.core.HistoricalApplicationMap, no quantization).
% Products: outputs/statistical_validation/{density_kl.mat, density_heatmap.pdf, kl_curve.pdf}
function statistical_validation(rootDir)
if nargin < 1, rootDir = fileparts(mfilename('fullpath')); end
repoRoot = fileparts(rootDir);
addpath(repoRoot);
outDir = fullfile(rootDir, 'outputs', 'statistical_validation');
if ~exist(outDir, 'dir'), mkdir(outDir); end

initial = [0.1512112145 0.4012213121 0.9012331921];
rGrid = 0.01:0.01:0.99;          % 99 points
bins = 256;                       % x in [0,1)
burnIn = 5000;
samples = 200000;

P = zeros(numel(rGrid), bins);
KL_nat = zeros(numel(rGrid), 1);
KL_bit = zeros(numel(rGrid), 1);
edges = linspace(0, 1, bins + 1);
for i = 1:numel(rGrid)
    m = chaos.core.HistoricalApplicationMap(rGrid(i));
    s = [initial, 0];
    for b = 1:burnIn, s = m.step(s); end
    xs = zeros(1, samples);
    for n = 1:samples
        s = m.step(s);
        xs(n) = s(1);
    end
    cnt = histcounts(xs, edges);
    p = cnt / sum(cnt);
    P(i, :) = p;
    nz = p > 0;
    KL_nat(i) = sum(p(nz) .* log(p(nz) * bins));   % nats, Q = uniform(1/bins)
    KL_bit(i) = KL_nat(i) / log(2);
    if mod(i, 10) == 0, fprintf('  statval %d/%d\n', i, numel(rGrid)); end
end
save(fullfile(outDir, 'density_kl.mat'), 'rGrid', 'edges', 'P', 'KL_nat', 'KL_bit', 'burnIn', 'samples', '-v7');

h1 = figure('Visible', 'off');
imagesc(rGrid, edges(1:end-1) + 0.5/bins, log10(P' + eps));
set(gca, 'YDir', 'normal');
colorbar;
xlabel('r'); ylabel('x_n'); title('log_{10} density of x-marginal');
saveas(h1, fullfile(outDir, 'density_heatmap.pdf'));
close(h1);

h2 = figure('Visible', 'off');
plot(rGrid, KL_nat, '-b', rGrid, KL_bit, '--r');
xlabel('r'); ylabel('D_{KL}(P || uniform)');
legend('nats', 'bits');
saveas(h2, fullfile(outDir, 'kl_curve.pdf'));
close(h2);

fprintf('statistical_validation done: KL nat [%.5f, %.5f], bits [%.5f, %.5f] (reference: ~[0.007, 0.013])\n', ...
    min(KL_nat), max(KL_nat), min(KL_bit), max(KL_bit));
end
