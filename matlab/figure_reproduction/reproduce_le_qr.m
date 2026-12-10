%  reproduce_le_qr.m — QR/Benettin Lyapunov spectrum of the continuous
% reference core over r in (0,1) for fig:mod_ly_qr (le_qr). Uses the in-repo
% +chaos implementation (chaos.dynamics.mapLyapunovSpectrum), whose algorithm
% matches the figure caption (Jacobian-based QR / Benettin).
% Products: outputs/le_qr/le_qr_spectrum.mat + le_qr_spectrum.pdf
function reproduce_le_qr(rootDir)
if nargin < 1, rootDir = fileparts(mfilename('fullpath')); end
repoRoot = fileparts(rootDir);          % matlab_experiments/
addpath(repoRoot);
outDir = fullfile(rootDir, 'outputs', 'le_qr');
if ~exist(outDir, 'dir'), mkdir(outDir); end

initial = [0.1512112145 0.4012213121 0.9012331921];
rGrid = 0.005:0.005:0.995;            % 199 points over (0,1)
transient = 1000;
iterations = 20000;
spec = zeros(numel(rGrid), 4);
for i = 1:numel(rGrid)
    spec(i, :) = chaos.dynamics.mapLyapunovSpectrum(rGrid(i), initial, transient, iterations);
    if mod(i, 20) == 0, fprintf('  le_qr %d/%d\n', i, numel(rGrid)); end
end
lam_nat = spec * log(2); % caption quotes natural-log units (ln 2^18 ~ 12.5)
save(fullfile(outDir, 'le_qr_spectrum.mat'), 'rGrid', 'spec', 'lam_nat', 'transient', 'iterations', '-v7');

h = figure('Visible', 'off');
plot(rGrid, lam_nat, 'LineWidth', 1);
xlabel('r'); ylabel('\lambda (nats/iteration)');
legend('\lambda_1', '\lambda_2', '\lambda_3', '\lambda_4');
saveas(h, fullfile(outDir, 'le_qr_spectrum.pdf'));
close(h);

twoPos = sum(lam_nat(:, 1) > 0 & lam_nat(:, 2) > 0);
fprintf(['reproduce_le_qr done: lambda1 mean %.3f max %.3f (target ~12.5); ', ...
    'two-positive fraction %d/%d; sum<0 fraction %d/%d\n'], ...
    mean(lam_nat(:, 1)), max(lam_nat(:, 1)), twoPos, numel(rGrid), ...
    sum(sum(lam_nat, 2) < 0), numel(rGrid));
end
