function path = plotSboxRun(runDir)
% Plot S-box metrics strictly from the saved sboxes.mat of a run. No metric
% is recomputed here: the values plotted are the ones persisted at run time.
% Writes plot.png into runDir and returns its path.
sboxesPath = fullfile(runDir, 'sboxes.mat');
if ~isfile(sboxesPath)
    error('chaos:io:NoArtifact', 'Missing sboxes.mat in %s', runDir);
end
d = load(sboxesPath);
if ~isfield(d, 'sboxes')
    error('chaos:io:NoArtifact', 'sboxes.mat has no ''sboxes'' variable.');
end
entries = d.sboxes;
N = numel(entries);
cnl = zeros(N, 8);
scalars = zeros(N, 5);
labels = cell(1, N);
for i = 1:N
    cnl(i, :) = entries(i).metrics.coordinateNonlinearity.values;
    scalars(i, :) = [entries(i).metrics.vectorNonlinearity.min, ...
        entries(i).metrics.bicNonlinearity.min, ...
        entries(i).metrics.differentialUniformity, ...
        entries(i).metrics.boomerangUniformity, ...
        entries(i).metrics.autocorrelation.max];
    labels{i} = sprintf('%d-bit f=%d g=%d', ...
        entries(i).bits, entries(i).first, entries(i).gen);
end

fig = figure('Visible', 'off', 'Position', [100 100 1000 420]);
subplot(1, 2, 1);
bar(cnl);
title('Coordinate nonlinearity');
xlabel('S-box index');
ylabel('NL');
set(gca, 'XTick', 1:N, 'XTickLabel', labels, 'XTickLabelRotation', 30);
ylim([0 128]);
grid on;

subplot(1, 2, 2);
bar(scalars);
legend({'vector NL', 'BIC-NL min', 'DU', 'BU', 'AC'}, 'Location', 'best');
title('Vector NL / BIC-NL / DU / BU / AC');
xlabel('S-box index');
set(gca, 'XTick', 1:N, 'XTickLabel', labels, 'XTickLabelRotation', 30);
grid on;

path = fullfile(runDir, 'plot.png');
print(fig, path, '-dpng', '-r120');
close(fig);
end
