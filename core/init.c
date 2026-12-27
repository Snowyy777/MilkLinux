#include <stdio.h>
#include <unistd.h>

int main(void)
{
    puts("Welcome to MilkLinux!");
    fflush(stdout);
    execl("/bin/bash", "bash", "--login", (char *)NULL);
    perror("execl /bin/bash");
    return 126;
}
