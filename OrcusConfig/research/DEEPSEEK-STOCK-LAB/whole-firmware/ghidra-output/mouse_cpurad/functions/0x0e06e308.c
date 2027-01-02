
undefined4 FUN_0e06e308(char *param_1)

{
  undefined4 *puVar1;
  undefined4 uVar2;
  code *pcVar3;
  
  uVar2 = 0;
  if (param_1 != (char *)0x0) {
    *(bool *)((uint)*(byte *)(DAT_0e06e350 + 4) * 0xe9 + DAT_0e06e350 + 0x57) = *param_1 != '\0';
    if ((*(int *)(DAT_0e06e354 + 4) != 0) &&
       (pcVar3 = *(code **)(*(int *)(DAT_0e06e354 + 4) + 0x1f), pcVar3 != (code *)0x0)) {
      (*pcVar3)();
    }
    FUN_0e0737f4(8,0xff);
    puVar1 = DAT_0e06e358;
    *(undefined1 *)((int)DAT_0e06e358 + 9) = 1;
    *puVar1 = 0;
    *(undefined2 *)(puVar1 + 1) = 0;
    *(undefined1 *)((int)puVar1 + 7) = 1;
    FUN_0e07022c(0x11);
    uVar2 = 1;
  }
  return uVar2;
}

