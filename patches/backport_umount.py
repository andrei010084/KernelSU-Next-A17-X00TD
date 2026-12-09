import os

# 1. Добавляем объявление в fs/internal.h
internal_h = "fs/internal.h"
with open(internal_h, "r") as f:
    content = f.read()

if "path_umount" not in content:
    target = "extern void __init mnt_init(void);"
    replacement = target + "\nint path_umount(struct path *path, int flags);"
    if target in content:
        content = content.replace(target, replacement, 1)
    else:
        content += "\nint path_umount(struct path *path, int flags);\n"
    with open(internal_h, "w") as f:
        f.write(content)
    print("Patched fs/internal.h")

# 2. Добавляем реализацию в fs/namespace.c
namespace_c = "fs/namespace.c"
with open(namespace_c, "r") as f:
    content = f.read()

if "int path_umount(" not in content:
    umount_code = """
static int can_umount(const struct path *path, int flags)
{
\tstruct mount *mnt = real_mount(path->mnt);

\tif (flags & ~(MNT_FORCE | MNT_DETACH | MNT_EXPIRE | UMOUNT_NOFOLLOW))
\t\treturn -EINVAL;
\tif (!may_mount())
\t\treturn -EPERM;
\tif (path->dentry != path->mnt->mnt_root)
\t\treturn -EINVAL;
\tif (!check_mnt(mnt))
\t\treturn -EINVAL;
\tif (mnt->mnt.mnt_flags & MNT_LOCKED)
\t\treturn -EINVAL;
\tif (flags & MNT_FORCE && !capable(CAP_SYS_ADMIN))
\t\treturn -EPERM;
\treturn 0;
}

int path_umount(struct path *path, int flags)
{
\tstruct mount *mnt = real_mount(path->mnt);
\tint ret;

\tret = can_umount(path, flags);
\tif (!ret)
\t\tret = do_umount(mnt, flags);

\tdput(path->dentry);
\tmntput_no_expire(mnt);
\treturn ret;
}
"""
    # Вставляем перед ksys_umount или SYSCALL_DEFINE2(umount
    for anchor in ["int ksys_umount(", "SYSCALL_DEFINE2(umount"]:
        if anchor in content:
            content = content.replace(anchor, umount_code + "\n" + anchor, 1)
            break
    else:
        content += umount_code

    with open(namespace_c, "w") as f:
        f.write(content)
    print("Patched fs/namespace.c")
