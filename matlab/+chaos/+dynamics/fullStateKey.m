function key = fullStateKey(snap)
% Canonical key over the FULL deterministic state of a historical-shift
% Sequence snapshot. Parameters (bits, r) are fixed for one detection run
% and therefore not part of the per-state key.
%
% Components that affect future transitions:
%   - quantized map state [x y z zDelay] (exact integers after 2^p scaling)
%   - auxiliary shift-generator state (prime + four 3-vectors of integers)
%   - recoveryOrigin, an unquantized double updated in the zero-recovery
%     branch; encoded losslessly via num2hex, NOT by 2^p scaling + rounding.
%
% Ever-increasing counters (sample/transition counts) are excluded: they do
% not affect transitions and would otherwise make every state appear unique.
bits = snap.config.bits;
vec = round(snap.state * 2^bits);
sg = snap.stepGenerator;
vec = [vec, sg.prime, sg.primary, sg.secondary, ...
    sg.originPrimary, sg.originSecondary];
key = sprintf('%d,', vec);
hx = num2hex(snap.recoveryOrigin(:).'); % 3x16 char, lossless double encoding
key = [key '#' reshape(hx.', 1, [])];
end
