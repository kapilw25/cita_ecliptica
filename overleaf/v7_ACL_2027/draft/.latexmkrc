# Fail the build when Figure 1 (the poster image) is not on page 1 (owner rule, Wed Dec 23 2026).
END {
    if ($? == 0 && -e '0_main.pdf') {
        my $rc = system('python3', '-I', 'main_alone.py');
        $? = 1 if $rc != 0;
    }
}
