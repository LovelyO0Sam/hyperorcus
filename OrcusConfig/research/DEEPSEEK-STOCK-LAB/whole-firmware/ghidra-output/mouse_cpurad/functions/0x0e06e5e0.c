
void FUN_0e06e5e0(undefined1 *param_1)

{
  undefined4 *puVar1;
  
  if (param_1 != (undefined1 *)0x0) {
    *(undefined1 *)(DAT_0e06e608 + 4) = *param_1;
    FUN_0e070b80(3);
    FUN_0e0737f4(8,0xff);
    puVar1 = DAT_0e06e60c;
    *(undefined1 *)((int)DAT_0e06e60c + 9) = 1;
    *puVar1 = 0;
    *(undefined2 *)(puVar1 + 1) = 0;
    *(undefined1 *)((int)puVar1 + 7) = 1;
  }
  return;
}

