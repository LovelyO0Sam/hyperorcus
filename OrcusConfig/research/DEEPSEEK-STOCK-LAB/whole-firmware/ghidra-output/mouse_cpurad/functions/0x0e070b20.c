
undefined4 FUN_0e070b20(uint param_1,int param_2,byte *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  if (param_2 == 0) {
    uVar1 = 0;
  }
  else if (param_3 == (byte *)0x0) {
    uVar1 = 0;
  }
  else {
    iVar3 = DAT_0e070b6c + 0xf0;
    iVar2 = DAT_0e070b6c;
    do {
      if (*(byte *)(iVar2 + 0x10) == param_1) {
        if (0x38 < *param_3) {
          *param_3 = 0x38;
        }
        FUN_0e0885fc(param_2,iVar2 + 0x18,*(undefined1 *)(iVar2 + 0x11));
        *param_3 = *(byte *)(iVar2 + 0x11);
      }
      iVar2 = iVar2 + 0x50;
      FUN_0e06e6e0();
    } while (iVar2 != iVar3);
    uVar1 = 1;
  }
  return uVar1;
}

