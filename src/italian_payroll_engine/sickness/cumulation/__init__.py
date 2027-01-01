"""CCNL sick pay counted over the sickness of several episodes.

The economic progression is counted on the treatment chain when
``reset_after_days`` links episodes, otherwise on the dates in the window.  The
band sets full pay, then steps or a reduced rate; job protection is a separate
rolling count.  An agreement may also reduce pay for short events by their rank
in the year.

The band is the one of the first day of the episode; ``results`` reports what
the days before ``SicknessWorker.known_from`` could change.
"""
