function ok = score_check(true_labels)
%SCORE_CHECK  Check your setup with the ground truth alone, before scoring any method.
%   ok = score_check(true_labels)
%
%   Scores the ground truth against itself (must be 1) and a guess of one state at every
%   time point (must be 0). If both hold, the files and the scorer are what they seem.
%   Base MATLAB or Octave only. Licence: Apache-2.0.

  if numel(unique(true_labels(:))) == 1
    % A one-state dataset: guessing one state is the right answer, so the 0 test cannot apply.
    fprintf('this dataset has one true state, so it has no oracle ceiling:\n');
    fprintf('the test is how many states your method finds, not the index\n');
    ok = numel(true_labels) >= 2;
    if ok, fprintf('your setup works\n'); else, fprintf('SETUP PROBLEM: the files are not what they seem\n'); end
    return
  end
  same = score_ari(true_labels, true_labels);
  flat = score_ari(true_labels, zeros(size(true_labels)));
  ok = same == 1 && abs(flat) < 1e-12;
  fprintf('the ground truth against itself:    %.3f (must be 1)\n', same);
  fprintf('one state guessed everywhere:       %.3f (must be 0)\n', flat);
  if ok
    fprintf('your setup works\n');
  else
    fprintf('SETUP PROBLEM: the files are not what they seem\n');
  end
end
