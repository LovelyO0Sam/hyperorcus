
bool FUN_0e06f688(uint param_1,int param_2,int param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  int iVar3;
  
  iVar3 = DAT_0e06f6e0;
  if ((param_3 != 0) && (param_4 != (undefined4 *)0x0)) {
    iVar2 = 0;
    do {
      iVar1 = iVar2 * 0x44 + iVar3;
      if (*(ushort *)(iVar1 + 0x19) == param_1) {
        iVar3 = *(int *)(iVar1 + 0x57);
        if (iVar3 != 0) {
          (*(code *)**(undefined4 **)(DAT_0e06f6e4 + 8))
                    (DAT_0e06f6e4,iVar3 + param_2,param_3,*param_4);
        }
        FUN_0e06e704();
        return iVar3 != 0;
      }
      iVar2 = iVar2 + 1;
      FUN_0e06e704();
    } while (iVar2 != 0x14);
  }
  return false;
}

