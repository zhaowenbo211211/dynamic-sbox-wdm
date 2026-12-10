function run = run_nist_input(bits, stsBinary)
% Generate NIST STS input for one PRNG precision: `seqCount` sequences of
% exactly `seqBits` bits each, LSB-first ASCII, concatenated into one file
% (each sequence truncated to 10^6 bits, unlike the legacy +8-bit overflow).
% Persists the rng seed, every initial value, bit length, bit order,
% bits-per-value, and the STS tool version/execution status. Does NOT run the
% STS tool here (that is an interactive external step; its status is recorded
% separately as 'not-executed' rather than 'failed' or 'ok').
%
% bits: 8 -> 12-bit values; 16 -> 10-bit values.
% stsBinary: optional path to the NIST STS `assess` binary (recorded only).
if nargin < 1 || isempty(bits), bits = 8; end
if nargin < 2, stsBinary = ''; end
bits = double(bits);
if ~ismember(bits, [8 16])
    error('chaos:nist:Bits', 'bits must be 8 or 16.');
end

root = fileparts(mfilename('fullpath'));
store = chaos.io.RunStore(fullfile(root, 'results'));

config = nistInputConfig(bits);
run = store.newRun(config.experiment, config, sourceFileList(root));

rng(config.rngSeed);
initialValues = zeros(config.seqCount, 3);
for s = 1:config.seqCount
    initialValues(s, :) = rand(1, 3);
end

outPath = fullfile(run.dir, config.outputFile);
fid = fopen(outPath, 'w');
if fid < 0
    error('chaos:nist:Write', 'Cannot open %s for writing.', outPath);
end
for s = 1:config.seqCount
    fprintf(fid, '%s', generateSequence(config, initialValues(s, :)));
end
fclose(fid);
run = store.addArtifact(run, config.outputFile, 'txt');

nistMeta = struct();
nistMeta.bits = config.bits;
nistMeta.bitsPerValue = config.bitsPerValue;
nistMeta.bitOrder = config.bitOrder;
nistMeta.seqCount = config.seqCount;
nistMeta.seqBits = config.seqBits;
nistMeta.rngSeed = config.rngSeed;
nistMeta.initialValues = initialValues;
nistMeta.sts = stsProbe(stsBinary);
chaos.io.writeAtomic(fullfile(run.dir, 'nist-input.json'), jsonencode(nistMeta));
run = store.addArtifact(run, 'nist-input.json', 'json');

report = store.validateRun(run.dir);
run = store.recordValidation(run, report);
if ~report.allOk
    run = store.setStatus(run, 'failed');
    error('chaos:io:ValidateFail', 'Self-validation failed for run %s', run.id);
end
run = store.setStatus(run, 'succeeded');
run.nistMeta = nistMeta;
end

function s = generateSequence(config, initial)
seqCfg = struct('bits', config.bits, 'r', config.r, 'initial', initial, ...
    'burnIn', config.burnIn, 'mode', config.mode);
prng = chaos.prng.HistoricalPrng(chaos.core.Sequence(seqCfg), config.variant);
values = prng.next(config.seqLength);
bits = chaos.nist.bitEncode(values, config.bitsPerValue);
bits = bits(1:config.seqBits);   % exactly seqBits per sequence
s = char('0' + bits);
end

function info = stsProbe(binaryPath)
info = struct('version', 'sts-2.1.2', 'binary', char(binaryPath), ...
    'exists', ~isempty(binaryPath) && isfile(binaryPath), ...
    'status', 'not-executed');
end

function c = nistInputConfig(bits)
c = struct();
c.experiment = sprintf('nist-input-%dbit', bits);
c.bits = bits;
if bits == 8
    c.bitsPerValue = 12;   % historical-8bit PRNG emits 12-bit values
else
    c.bitsPerValue = 10;   % historical-16bit PRNG emits 10-bit values
end
c.variant = sprintf('historical-%dbit', bits);
c.bitOrder = 'lsb-first';
c.seqCount = 100;
c.seqBits = 1e6;
c.seqLength = ceil(c.seqBits / c.bitsPerValue);
c.r = 0.3353345323424282356788233445555;
c.burnIn = 1000;
c.mode = 'historical-shift';
c.rngSeed = bits * 1000 + 1;
c.outputFile = sprintf('nist_input_%dbit.txt', bits);
c.requiredArtifacts = {c.outputFile, 'nist-input.json'};
end

function files = sourceFileList(root)
d = dir(fullfile(root, '**', '*.m'));
files = cell(numel(d), 1);
for i = 1:numel(d)
    files{i} = fullfile(d(i).folder, d(i).name);
end
end
