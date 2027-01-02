
void FUN_0e06e3b0(undefined1 *param_1)

{
  undefined4 *puVar1;
  code *pcVar2;
  
  if (param_1 != (undefined1 *)0x0) {
    *(undefined1 *)((uint)*(byte *)(DAT_0e06e3f0 + 4) * 0xe9 + DAT_0e06e3f0 + 0x5b) = *param_1;
    if ((*(int *)(DAT_0e06e3f4 + 4) != 0) &&
       (pcVar2 = *(code **)(*(int *)(DAT_0e06e3f4 + 4) + 0x1b), pcVar2 != (code *)0x0)) {
      (*pcVar2)();
    }
    FUN_0e0737f4(8,0xff);
    FUN_0e07022c(7);
    puVar1 = DAT_0e06e3f8;
    *(undefined1 *)((int)DAT_0e06e3f8 + 9) = 1;
    *puVar1 = 0;
    *(undefined2 *)(puVar1 + 1) = 0;
    *(undefined1 *)((int)puVar1 + 7) = 1;
  }
  return;
}

