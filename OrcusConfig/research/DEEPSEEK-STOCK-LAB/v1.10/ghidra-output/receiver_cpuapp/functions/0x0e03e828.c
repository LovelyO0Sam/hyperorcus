
undefined4 FUN_0e03e828(int *param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = DAT_0e03e864;
  if (*(char *)(DAT_0e03e864 + 0xac) == '\0') {
    FUN_0e042fe0(DAT_0e03e864 + 0x10,0,0x80);
    *(undefined4 *)(*param_1 + 0x14c) = 0;
    FUN_0e03cebc(0x69);
    uVar2 = DAT_0e03e868;
    *(undefined1 *)(iVar1 + 0xac) = 1;
    *(undefined4 *)(iVar1 + 0x98) = 1;
  }
  else {
    uVar2 = DAT_0e03e86c;
  }
  return uVar2;
}

