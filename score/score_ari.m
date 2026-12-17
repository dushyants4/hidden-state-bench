function ari = score_ari(true_labels, guessed_labels)
%SCORE_ARI  Score a state-inference method against the ground truth.
%   ari = score_ari(true_labels, guessed_labels)
%
%   The adjusted Rand index (Hubert and Arabie, 1985): how well two ways of labelling the
%   same time points agree, corrected for chance. It is 1 when they agree exactly (whatever
%   names the labels have) and about 0 when they agree no better than chance. Guessing one
%   state everywhere scores exactly 0.
%
%   Both inputs hold one whole number per time point, in the same order. A matrix
%   (recordings x time points) is read row by row, the same order as the Python scorer.
%   For the normalised ARI, divide by the oracle ceiling that ships with each dataset
%   (oracle_ari): normalised = ari / oracle_ari.
%
%   Base MATLAB or Octave only; no toolbox. Licence: Apache-2.0.

  a = reshape(true_labels.', [], 1);
  b = reshape(guessed_labels.', [], 1);
  if numel(a) ~= numel(b)
    error('score_ari:length', 'the two labellings differ in length: %d and %d', numel(a), numel(b));
  end
  n = numel(a);
  if n < 2
    error('score_ari:short', 'need at least two time points');
  end
  [~, ~, ai] = unique(a);
  [~, ~, bi] = unique(b);
  table = accumarray([ai(:), bi(:)], 1);

  pairs = @(c) sum(c(:) .* (c(:) - 1) / 2);
  index = pairs(table);
  rows = pairs(sum(table, 2));
  cols = pairs(sum(table, 1));
  total = n * (n - 1) / 2;
  expected = rows * cols / total;
  best = (rows + cols) / 2;
  if best == expected
    % Both labellings put every point in one group, or every point in its own group:
    % they agree exactly, and the index is 1 by convention.
    ari = 1;
  else
    ari = (index - expected) / (best - expected);
  end
end
