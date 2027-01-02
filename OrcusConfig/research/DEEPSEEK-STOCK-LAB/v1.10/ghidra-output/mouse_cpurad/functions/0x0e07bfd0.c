
int FUN_0e07bfd0(int param_1,int param_2,undefined4 param_3)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  
  iVar2 = DAT_0e07c00c;
  bVar1 = *(byte *)(param_1 + 4);
  iVar3 = (uint)bVar1 * 0xc;
  iVar4 = DAT_0e07c00c + iVar3;
  if (*(char *)(iVar4 + 8) == '\0') {
    *(undefined4 *)(DAT_0e07c00c + iVar3) = param_3;
    if (param_2 == 0) {
      iVar3 = DAT_0e07c010;
    }
    else {
      *(undefined4 *)(iVar4 + 4) = *(undefined4 *)(param_2 + 8);
      iVar3 = FUN_0e07bf00();
    }
    *(bool *)((uint)bVar1 * 0xc + iVar2 + 8) = iVar3 == DAT_0e07c010;
  }
  else {
    iVar3 = DAT_0e07c014;
  }
  return iVar3;
}

