
void FUN_0e06e604(undefined1 *param_1)

{
  undefined4 *puVar1;
  
  if (param_1 != (undefined1 *)0x0) {
    *(undefined1 *)(DAT_0e06e62c + 4) = *param_1;
    FUN_0e070ba8(3);
    FUN_0e07381c(8,0xff);
    puVar1 = DAT_0e06e630;
    *(undefined1 *)((int)DAT_0e06e630 + 9) = 1;
    *puVar1 = 0;
    *(undefined2 *)(puVar1 + 1) = 0;
    *(undefined1 *)((int)puVar1 + 7) = 1;
  }
  return;
}

