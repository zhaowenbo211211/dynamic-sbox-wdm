function out = bifurcation(rGrid, initial, burnIn, keep)
% Bifurcation data of the continuous core map: for each r, burn in then
% record the first observable (x) for `keep` successive iterations.
rGrid = rGrid(:)';
out = struct();
out.mapVersion = chaos.core.HistoricalApplicationMap.Version;
out.rGrid = rGrid;
out.initial = initial;
out.burnIn = burnIn;
out.keep = keep;
out.observable = 'x';
out.x = zeros(numel(rGrid), keep);
for i = 1:numel(rGrid)
    m = chaos.core.HistoricalApplicationMap(rGrid(i));
    s = [initial 0];
    for k = 1:burnIn, s = m.step(s); end
    for k = 1:keep, s = m.step(s); out.x(i, k) = s(1); end
end
end
