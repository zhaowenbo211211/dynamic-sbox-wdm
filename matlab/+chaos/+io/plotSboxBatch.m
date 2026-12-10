function path = plotSboxBatch(runDir)
% Plot S-box metric distributions strictly from the saved sboxes.mat of a
% batch run. No metric is recomputed here: the values plotted are the ones
% persisted at run time. Writes plot.png into runDir and returns its path.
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
vnl = arrayfun(@(e) e.metrics.vectorNonlinearity.min, entries);
cnlMean = arrayfun(@(e) e.metrics.coordinateNonlinearity.mean, entries);
du = arrayfun(@(e) e.metrics.differentialUniformity, entries);
bu = arrayfun(@(e) e.metrics.boomerangUniformity, entries);
ac = arrayfun(@(e) e.metrics.autocorrelation.max, entries);

fig = figure('Visible', 'off', 'Position', [100 100 1100 720]);
dist(vnl, 1, 'Vector nonlinearity (min)', N);
dist(cnlMean, 2, 'Coordinate NL (mean)', N);
dist(du, 3, 'Differential uniformity', N);
dist(bu, 4, 'Boomerang uniformity', N);
dist(ac, 5, 'Autocorrelation (max)', N);
sgtitle(sprintf('%s  (%d S-boxes)', entries(1).variant, N));

path = fullfile(runDir, 'plot.png');
print(fig, path, '-dpng', '-r120');
close(fig);
end

function dist(v, idx, name, N)
subplot(3, 2, idx);
histogram(v, 'FaceColor', [0.3 0.5 0.8]);
title(sprintf('%s  (n=%d)', name, N));
xlabel('value');
ylabel('count');
grid on;
end
