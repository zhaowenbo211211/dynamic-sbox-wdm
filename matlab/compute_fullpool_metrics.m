function stats = compute_fullpool_metrics(maxN)
% Compute the four full-pool S-Box metrics (mean coordinate NL, mean BIC-NL,
% mean SAC, mean BIC-SAC) using the +chaos package definitions.
% maxN (default Inf): evaluate only the first maxN rows (quick mode).
if nargin < 1, maxN = Inf; end
here = fileparts(mfilename('fullpath'));
addpath(here);
d = load(fullfile(here, '..', 'data', 'sboxes', 'sboxes_25351_16bit.mat'));
M = d.Muniq;
n = min(size(M, 1), maxN);
nlMean = zeros(n, 1); bicNlMean = zeros(n, 1);
sacMean = zeros(n, 1); bicSacMean = zeros(n, 1);
for i = 1:n
    S = double(M(i, :));
    nlMean(i) = chaos.sbox.coordinateNonlinearity(S).mean;
    bicNlMean(i) = chaos.sbox.bicNonlinearity(S).mean;
    sacMean(i) = chaos.sbox.sacMatrix(S).mean;
    bicSacMean(i) = chaos.sbox.bicSacMatrix(S).mean;
end
stats = struct('n', n, 'nl_mean', mean(nlMean), 'bicnl_mean', mean(bicNlMean), ...
    'sac_mean', mean(sacMean), 'bicsac_mean', mean(bicSacMean));
if n == size(M, 1)
    outDir = fullfile(here, 'out');
    if ~exist(outDir, 'dir'), mkdir(outDir); end
    T = table((1:n).', nlMean, bicNlMean, sacMean, bicSacMean, ...
        'VariableNames', {'idx', 'nl_mean', 'bicnl_mean', 'sac_mean', 'bicsac_mean'});
    writetable(T, fullfile(outDir, 'fullpool_metrics_recomputed.csv'));
end
fprintf('compute_fullpool_metrics: n=%d nl=%.4f bicnl=%.4f sac=%.6f bicsac=%.6f\n', ...
    n, stats.nl_mean, stats.bicnl_mean, stats.sac_mean, stats.bicsac_mean);
end
