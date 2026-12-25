# Interrupted native saves

The [Gyr driver](driver.gyr) runs the production replacement path on a
scratch file containing exactly `keep-original`. It exits with 0 only if a
write fails and the destination is unchanged. The two macOS probes below
limit only the child process. The first converts a short write into an OS
error and the second terminates the child with SIGXFSZ.

From the repository root in zsh, run

```sh
d=$(mktemp -d)
mkdir "$d/src"
cp gyr.toml gyr.lock "$d"
cp -R src/{circuit,editor,project,handoff,storage} "$d/src"
cp bench/replace/driver.gyr "$d/src/main.gyr"
../gyr/build/gyr build --locked "$d" -o "$d/probe"
(
    cd "$d" || exit 1
    printf keep-original >test.rooksch
    /bin/bash -c 'ulimit -c 0; trap "" XFSZ; ulimit -f 1; exec ./probe'
    echo "Handled error status $?"
    /bin/bash -c 'ulimit -c 0; ulimit -f 1; exec ./probe'
    echo "Termination status $?"
    cat test.rooksch
    ls -la
)
```

On macOS arm64, both destinations retained the sentinel. The handled
failure returned 0 and removed its temporary file. The terminated child
returned 153 and left a private 1,024-byte sibling in the scratch directory.
A file-size limit exercises short writes and interruption. A real device
running out of space can also fail at flush or rename and needs separate
testing.
