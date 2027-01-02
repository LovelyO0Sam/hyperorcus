
bool FUN_0e06e584(char *param_1)

{
  undefined4 *puVar1;
  
  if (param_1 != (char *)0x0) {
    *(bool *)((uint)*(byte *)(DAT_0e06e5bc + 4) * 0xe9 + DAT_0e06e5bc + 0xf) = *param_1 != '\0';
    FUN_0e07381c(8,0xff);
    puVar1 = DAT_0e06e5c0;
    *(undefined1 *)((int)DAT_0e06e5c0 + 9) = 1;
    *puVar1 = 0;
    *(undefined2 *)(puVar1 + 1) = 0;
    *(undefined1 *)((int)puVar1 + 7) = 1;
    FUN_0e070254(0x22);
  }
  return param_1 != (char *)0x0;
}

