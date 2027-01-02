
undefined4 FUN_0e03cb64(int param_1,undefined1 *param_2)

{
  int iVar1;
  undefined4 uVar2;
  
  if ((*(uint *)(DAT_0e03cbd8 + 0x28) & 0x10) == 0) {
    uVar2 = 0x10;
  }
  else {
    uVar2 = 0x11;
  }
  if ((*(uint *)(DAT_0e03cbd8 + 0x28) & 8) != 0) {
    uVar2 = 0x12;
  }
  if (*(int *)(DAT_0e03cbd8 + 0x28) << 0x1e < 0) {
    if ((*(int *)(DAT_0e03cbd8 + 0x28) << 0x18 < 0) && (param_1 != 0)) {
      *(uint *)(DAT_0e03cbd8 + 0x28) = *(uint *)(DAT_0e03cbd8 + 0x28) & 0xffffff7f;
    }
    uVar2 = 0x13;
  }
  iVar1 = DAT_0e03cbd8;
  if ((*(uint *)(DAT_0e03cbd8 + 0x28) & 1) != 0) {
    uVar2 = 0x14;
  }
  if ((*(uint *)(DAT_0e03cbd8 + 0x28) & 0x20) != 0) {
    uVar2 = 0x15;
  }
  if (*(int *)(DAT_0e03cbd8 + 0x28) << 0x1a < 0) {
    *(uint *)(DAT_0e03cbd8 + 0x24) = *(uint *)(DAT_0e03cbd8 + 0x24) & 0xffffdfff;
  }
  *(uint *)(iVar1 + 0x28) = *(uint *)(iVar1 + 0x28) | 0xff;
  *param_2 = 0;
  return uVar2;
}

