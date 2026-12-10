function out = quantizedDistribution(r, initial, burnIn, bits, samples, bins)
% Finite-precision distribution of the quantized core (mode 'quantized-map',
% no bit-mixer). Returns a coarse `bins`-bin probability histogram and the
% full 2^bits lattice PMF with its normalized entropy.
seqCfg = struct('bits', bits, 'r', r, 'initial', initial, ...
    'burnIn', burnIn, 'mode', 'quantized-map');
seq = chaos.core.Sequence(seqCfg);
data = seq.next(samples);
x = data(:, 1);

out = struct();
out.bits = bits;
out.r = r;
out.initial = initial;
out.burnIn = burnIn;
out.samples = samples;
out.bins = bins;
out.observable = 'x';

edges = linspace(0, 1, bins + 1);
counts = histcounts(x, edges);
out.edges = edges;
out.prob = counts / sum(counts);

latticeSize = 2^bits;
idx = round(x * 2^bits) + 1;
idx = min(max(idx, 1), latticeSize);
pmf = accumarray(idx, 1, [latticeSize 1])';
pmf = pmf / sum(pmf);
out.latticeSize = latticeSize;
out.pmf = pmf;
out.entropyNormalized = chaos.dynamics.normalizedEntropy(pmf);
out.supportSize = sum(pmf > 0);
end
