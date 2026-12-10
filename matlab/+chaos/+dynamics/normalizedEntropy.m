function h = normalizedEntropy(p)
% Normalized Shannon entropy in log2, in [0,1]. Zero-probability terms are
% treated as 0*log2(0) = 0 per the mathematical definition. The input is
% re-normalized, so raw counts are also accepted.
validateattributes(p, {'double'}, {'real', 'finite', 'nonnegative'});
p = p(:)';
s = sum(p);
if s <= 0
    error('chaos:dynamics:EmptyPmf', 'Probability vector has zero total mass.');
end
p = p / s;
k = numel(p);
if k <= 1
    h = 0;
    return;
end
terms = zeros(1, k);
nz = p > 0;
terms(nz) = -p(nz) .* log2(p(nz));
h = sum(terms) / log2(k);
end
