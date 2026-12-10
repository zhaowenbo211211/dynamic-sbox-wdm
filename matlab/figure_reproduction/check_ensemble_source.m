%  check_ensemble_source.m — locate the true data source of
% fig:ensemble-statistics (caption: coordNL mean 105.3 range [100,109];
% SAC mean 0.5022 range [0.4893,0.5191]) and of the "Proposed S-Box" row of
% tab:Performance-comparison-of (NL 112/104/108.3, BIC-NL 105.7, SAC 0.504,
% BU 18, DP 0.039). Candidates: Core_Program_and_Data legacy 1000 pool and
% the  full-enumeration 25,351 pool.
function check_ensemble_source(rootDir)
if nargin < 1, rootDir = fileparts(mfilename('fullpath')); end
repoRoot = fileparts(rootDir);
addpath(repoRoot);
outDir = fullfile(rootDir, 'outputs', 'ensemble_check');
if ~exist(outDir, 'dir'), mkdir(outDir); end

%% Pool A: legacy 1000-SBox list (original pipeline product)
matA = fullfile(repoRoot, 'Core_Program_and_Data', 'sbox_list_1000_16bit.mat');
if exist(matA, 'file')
    dA = load(matA);
    sboxesA = extractSboxes(dA.sbox_list);
    report = evalPool(sboxesA, 'legacy_pool_1000', outDir);
    printReport(report);
end

%% Pool B: full enumeration dedup pool (25351)
matB = fullfile(repoRoot, 'results', 'sbox-full-enumeration-16bit', ...
    '20261113_001332_569', 'sbox_full_enumeration_16bit_dedup.mat');
if exist(matB, 'file')
    dB = load(matB);
    if isfield(dB, 'Muniq')
        sboxesB = dB.Muniq;
    elseif isfield(dB, 'uniqList')
        sboxesB = extractSboxes(dB.uniqList);
    else
        error(':unexpectedMat', 'no sbox field in %s', matB);
    end
    report = evalPool(sboxesB, 'full_enum_pool_25351', outDir);
    printReport(report);
end
%% Pool C: original full-enumeration list (Core_Program_and_Data, legacy pipeline)
matC = fullfile(repoRoot, 'Core_Program_and_Data', 'sbox_list_full_16bit.mat');
if exist(matC, 'file')
    dC = load(matC);
    if isfield(dC, 'sbox_list')
        sboxesC = extractSboxes(dC.sbox_list);
    else
        fnC = setdiff(fieldnames(dC), {'__header__', '__version__', '__globals__'});
        sboxesC = extractSboxes(dC.(fnC{1}));
    end
    report = evalPool(sboxesC, 'legacy_pool_full_16bit', outDir);
    printReport(report);
end
fprintf('check_ensemble_source done\n');
end

function sboxes = extractSboxes(s)
% normalize common containers to an N x 256 uint8 matrix
if isnumeric(s) && ndims(s) == 2 && size(s, 2) == 256
    sboxes = uint8(s);
elseif iscell(s)
    n = numel(s); sboxes = zeros(n, 256, 'uint8');
    for i = 1:n
        v = s{i}; v = v(:).';
        if numel(v) == 256, sboxes(i, :) = uint8(v); end
    end
elseif isstruct(s) && isfield(s, 'sbox')
    n = numel(s); sboxes = zeros(n, 256, 'uint8');
    for i = 1:n, sboxes(i, :) = uint8(s(i).sbox(:).'); end
else
    error('unrecognized sbox container');
end
end

function report = evalPool(sboxes, tag, outDir)
n = size(sboxes, 1);
coordMax = zeros(n, 1); coordMin = zeros(n, 1); coordAvg = zeros(n, 1);
sacMean = zeros(n, 1);
best = [];
for i = 1:n
    S = double(sboxes(i, :));
    nl = chaos.sbox.coordinateNonlinearity(S);
    coordMax(i) = nl.max; coordMin(i) = nl.min; coordAvg(i) = nl.mean;
    sacMean(i) = chaos.sbox.sacMatrix(S).mean;
    % candidate matching the "Proposed" row: Max 112 Min 104 Avg 108.3(+-0.15)
    if nl.max == 112 && nl.min == 104 && abs(nl.mean - 108.3) < 0.15
        m = chaos.sbox.evaluateSbox(S);
        best(end+1).idx = i; %#ok<AGROW>
        best(end).nl = nl;
        best(end).metrics = m;
    end
end
report = struct('tag', tag, 'n', n, ...
    'coordAvg', struct('mean', mean(coordAvg), 'min', min(coordAvg), 'max', max(coordAvg)), ...
    'coordMaxMax', max(coordMax), 'coordMinMax', max(coordMin), ...
    'sacMean', struct('mean', mean(sacMean), 'min', min(sacMean), 'max', max(sacMean)), ...
    'proposedCandidates', best);
save(fullfile(outDir, [tag '_stats.mat']), 'report', 'coordAvg', 'coordMax', 'coordMin', 'sacMean', '-v7');
end

function printReport(r)
fprintf('--- pool %s (n=%d) ---\n', r.tag, r.n);
fprintf('coordNL avg: mean %.4f range [%.2f, %.2f] (caption: 105.3 / [100,109])\n', ...
    r.coordAvg.mean, r.coordAvg.min, r.coordAvg.max);
fprintf('coordNL max-over-pool: %d (row claims 112); min-over-pool: %d (row claims >=104)\n', ...
    r.coordMaxMax, r.coordMinMax);
fprintf('SAC mean: %.4f range [%.4f, %.4f] (caption: 0.5022 / [0.4893,0.5191])\n', ...
    r.sacMean.mean, r.sacMean.min, r.sacMean.max);
fprintf('Proposed-row candidates (112/104/108.3): %d\n', numel(r.proposedCandidates));
end
