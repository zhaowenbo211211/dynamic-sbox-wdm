function ok = checkSbox(sbox, maxDef)
% Legacy check_sbox: all 255 consecutive absolute differences, plus the
% wrap-around pair (sbox(1) vs sbox(256)), must exceed 2, and the DDT max
% must not exceed maxDef. The legacy "reset to identity on failure" is
% dead code (the return value is already decided); it is omitted.
validateattributes(sbox, {'double'}, {'vector','numel',256,'integer','nonnegative','finite'});
validateattributes(maxDef, {'double'}, {'scalar','integer','nonnegative','finite'});
for i = 1:255
    if abs(sbox(i) - sbox(i+1)) <= 2
        ok = false;
        return;
    end
end
if abs(sbox(1) - sbox(256)) <= 2
    ok = false;
    return;
end
ok = chaos.sbox.diffTableMax(sbox) <= maxDef;
end
