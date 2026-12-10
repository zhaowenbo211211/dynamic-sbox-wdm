function result = run_sbox_full_enumeration_par(W)
% : candidate-level parallel full enumeration (bit-identical protocol to
%  serial driver). parfor over First (255 slices) when W>1; a plain
% serial for-loop when W==1 (a bare parfor would auto-start the default
% 6-worker pool and corrupt the T1 baseline).
% Each worker owns an independent PRNG instance built from the identical
% fixture config; no shared stream state. Delivery list is merged in serial
% order (First asc, Gen asc).

R = 0.3353345323424282356788233445555;
INIT = [0.1233445235248502828958285828512 ...
        0.2837749944432424234098572521321 ...
        0.3588488822858238582854828582821];

allGens = chaos.sbox.sboxGenList();   % 128 coprime gens (shared constant)
nFirst = 255;

sboxByFirst = cell(nFirst, 1);
attByFirst = cell(nFirst, 1);
totAttByFirst = zeros(nFirst, 1);

if W > 1
    delete(gcp('nocreate'));
    parpool('local', W);
    tic;
    parfor f = 1:nFirst
        [boxes, atts, totAtt] = runFirst(f, allGens, R, INIT);
        sboxByFirst{f} = boxes;
        attByFirst{f} = atts;
        totAttByFirst(f) = totAtt;
    end
    elapsed = toc;
else
    tic;
    for f = 1:nFirst
        [boxes, atts, totAtt] = runFirst(f, allGens, R, INIT);
        sboxByFirst{f} = boxes;
        attByFirst{f} = atts;
        totAttByFirst(f) = totAtt;
    end
    elapsed = toc;
end

sboxList = [sboxByFirst{:}];
attempts = [attByFirst{:}];
result = struct();            % scalar struct via field assignment (struct(...) with a
result.sboxList = sboxList;   % cell value would distribute into a numel(cell) array)
result.attempts = attempts;
result.totalAttempts = sum(totAttByFirst);
result.kept = numel(sboxList);
result.elapsed_s = elapsed;
result.W = W;
result.acceptance = numel(sboxList) / sum(totAttByFirst);

fprintf('[] W=%d: kept=%d, attempts=%d, elapsed=%.1fs, acceptance=%.4f\n', ...
    W, result.kept, result.totalAttempts, elapsed, result.acceptance);
end

function [boxes, atts, totAtt] = runFirst(f, allGens, R, INIT)
% One First slice: exact  serial protocol per candidate.
STREAM_WORDS = 52801; MAXATT = 200; MAXDEF = 10; SWAPT = 2;
cfg = struct('bits', 16, 'r', R, 'initial', INIT, 'burnIn', 1000, 'mode', 'historical-shift');
prng = chaos.prng.HistoricalPrng(chaos.core.Sequence(cfg), 'historical-16bit');
stream = prng.next(STREAM_WORDS);   % identical stream prefix on every worker

first = f;
now = first;                         % legacy drift semantics: reset per First only
boxes = {};
atts = [];
totAtt = 0;
for gi = 1:numel(allGens)
    gen = allGens(gi);
    sInit = zeros(1, 256);
    for j = 1:256
        sInit(j) = now;
        now = mod(now + gen, 256);
    end
    point = 1;                       % cursor reset per candidate
    for attempt = 1:MAXATT
        [sbox, point] = chaos.sbox.genSboxInit(stream, point, sInit);
        [sbox, point] = chaos.sbox.swapColumnRow(sbox, stream, point, SWAPT);
        totAtt = totAtt + 1;
        if chaos.sbox.checkSbox(sbox, MAXDEF)
            boxes{end+1} = sbox;
            atts(end+1) = attempt;
            break;
        end
    end
end
end
