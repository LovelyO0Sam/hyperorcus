
int FUN_0e0b8500(int param_1,int param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  
  uVar1 = DAT_0e0b8544;
  iVar3 = 0;
  iVar4 = param_1 + 0x1c;
  while( true ) {
    if (param_2 <= iVar3) {
      *(char *)(param_1 + 0x18) = (char)param_2;
      FUN_0e0c2282(param_1 + 8,param_3);
      return 0;
    }
    iVar2 = FUN_0e0bd8ba(iVar4,uVar1);
    if (iVar2 < 0) break;
    *(char *)(iVar4 + 0x20) = (char)iVar3;
    iVar3 = iVar3 + 1;
    iVar4 = iVar4 + 0x24;
  }
  return iVar2;
}

