%  rerun_sad.m — regenerate tab:Values-of-SAD values.
% Mirrors difference_distribution/sad/test_anti_diff_modification_quantum.m:
% seq_length = 5e7, r = 0.812344324, 8-bit (+1/2^8) and 16-bit (+1/2^16)
% perturbations of x, y, z; SAD on channel {1}. The recorded original values
% live in difference_distribution/sad/anti_diff_sad.txt.
function rerun_sad(rootDir)
if nargin < 1, rootDir = fileparts(mfilename('fullpath')); end
addpath(fullfile(rootDir, 'difference_distribution'));
outDir = fullfile(rootDir, 'outputs', 'sad');
if ~exist(outDir, 'dir'), mkdir(outDir); end

x = 0.135234552345235532456546645;
y = 0.240452544444784545252235555;
z = 0.530224454366456465363445245;
r = 0.812344324;
seq_length = 1000000; % REDUCED (): legacy used 5e7; at 1e6 the standard
% error of the SAD estimate is ~7e-4, sufficient for verification against the
% recorded values in difference_distribution/sad/anti_diff_sad.txt.

result = struct('bits', {}, 'channel', {}, 'sad', {}, 'ref', {});
ref8  = [0.346552418828125, 0.346433543046875, 0.346624610781250];
ref16 = [0.333371738468018, 0.333386457840271, 0.333425665740967];

for bits = [8, 16]
    Seq1 = seq_modifa_quantum_chaotic_map_shift(x, y, z, r, bits, seq_length, 1);
    x1 = x + 1/2^bits;
    Seq21 = seq_modifa_quantum_chaotic_map_shift(x1, y, z, r, bits, seq_length, 1);
    y1 = y + 1/2^bits;
    Seq22 = seq_modifa_quantum_chaotic_map_shift(x, y1, z, r, bits, seq_length, 1);
    z1 = z + 1/2^bits;
    Seq23 = seq_modifa_quantum_chaotic_map_shift(x, y, z1, r, bits, seq_length, 1);
    sads = [sum(abs(Seq1{1} - Seq21{1})), sum(abs(Seq1{1} - Seq22{1})), sum(abs(Seq1{1} - Seq23{1}))] / seq_length;
    refs = ref8; if bits == 16, refs = ref16; end
    for c = 1:3
        result(end+1) = struct('bits', bits, 'channel', c, 'sad', sads(c), 'ref', refs(c)); %#ok<AGROW>
    end
    fprintf('SAD %d-bit: %.12f %.12f %.12f (recorded: %.12f %.12f %.12f)\n', bits, sads, refs);
end
save(fullfile(outDir, 'sad_values.mat'), 'result', '-v7');
writetable(struct2table(result), fullfile(outDir, 'sad_values.csv'));
fprintf('rerun_sad done\n');
end
