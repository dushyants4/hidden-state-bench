% SELFTEST  Check score_ari before you trust it. Run: selftest  (MATLAB or Octave)
% Every case has an answer worked out by hand from the formula, so a wrong scorer fails here.

cases = {
  'identical labels',             [0 0 1 1 2 2], [0 0 1 1 2 2], 1
  'same groups, other names',     [0 0 1 1 2 2], [5 5 3 3 9 9], 1
  'one state guessed everywhere', [0 0 1 1 2 2], [7 7 7 7 7 7], 0
  'one group split in two',       [0 0 1 1],     [0 0 1 2],     4 / 7
  'two groups cut in three',      [0 0 0 1 1 1], [0 0 1 1 2 2], 0.8 / 3.3
};
failed = 0;
for k = 1:size(cases, 1)
  got = score_ari(cases{k, 2}, cases{k, 3});
  ok = abs(got - cases{k, 4}) < 1e-12;
  failed = failed + ~ok;
  if ok, word = 'pass'; else, word = 'FAIL'; end
  fprintf('%s  %s: %.6f (expected %.6f)\n', word, cases{k, 1}, got, cases{k, 4});
end

% A matrix (recordings x time points) scores the same as its rows laid end to end.
truth = [0 1 2 3 4 0 1 2; 4 3 2 1 0 4 3 2];
guess = [0 1 2 3 3 0 1 2; 4 3 2 1 0 4 4 2];
flat = score_ari(reshape(truth.', 1, []), reshape(guess.', 1, []));
ok = score_ari(truth, guess) == flat;
failed = failed + ~ok;
if ok, word = 'pass'; else, word = 'FAIL'; end
fprintf('%s  a matrix is read row by row: %.6f\n', word, flat);

if failed == 0
  fprintf('all checks passed\n');
else
  error('selftest:failed', '%d check(s) FAILED', failed);
end
