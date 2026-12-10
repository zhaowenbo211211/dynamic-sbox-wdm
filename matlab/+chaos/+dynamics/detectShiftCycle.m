function out = detectShiftCycle(r, initial, burnIn, bits, budget)
% Full-state cycle detection for the historical-shift sequence, whose
% deterministic state includes the auxiliary shift generator. Uses the
% Sequence snapshot key (17 scalar components) so a repeat cannot be
% claimed from the three output components alone.
seqCfg = struct('bits', bits, 'r', r, 'initial', initial, ...
    'burnIn', burnIn, 'mode', 'historical-shift');
seq = chaos.core.Sequence(seqCfg);
step = @(s) advanceSeq(s);
key = @(s) chaos.dynamics.fullStateKey(s.snapshot());
out = chaos.dynamics.detectCycle(step, key, seq, budget, 20);
end

function s = advanceSeq(s)
s.next(1);
end
