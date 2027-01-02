
undefined4 FUN_0e07b424(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  byte bVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  
  iVar2 = DAT_0e07b464;
  bVar1 = *(byte *)(param_1 + 4);
  iVar4 = (uint)bVar1 * 0x14;
  iVar5 = DAT_0e07b464 + iVar4;
  if (*(char *)(iVar5 + 8) == '\0') {
    *(undefined4 *)(DAT_0e07b464 + iVar4) = param_3;
    *(undefined4 *)(iVar5 + 4) = param_4;
    if (param_2 != 0) {
      *(undefined1 *)(iVar5 + 0x10) = *(undefined1 *)(param_2 + 0x1c);
      FUN_0e07b310();
    }
    uVar3 = DAT_0e07b468;
    *(undefined1 *)((uint)bVar1 * 0x14 + iVar2 + 8) = 1;
  }
  else {
    uVar3 = DAT_0e07b46c;
  }
  return uVar3;
}

