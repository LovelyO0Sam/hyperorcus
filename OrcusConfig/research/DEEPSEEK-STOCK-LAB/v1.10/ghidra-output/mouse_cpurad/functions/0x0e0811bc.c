
int FUN_0e0811bc(undefined4 param_1,uint param_2,undefined4 param_3,undefined4 param_4)

{
  uint uVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  int iVar5;
  int iVar6;
  uint local_24;
  undefined4 uStack_20;
  
  local_24 = param_2;
  uStack_20 = param_3;
  uVar1 = FUN_0e074e44(param_1,&local_24,param_3,param_4,param_1);
  uVar4 = 0;
  iVar6 = 0;
  do {
    if (uVar1 <= uVar4) {
      return iVar6;
    }
    iVar5 = local_24 + uVar4 * 0xc;
    uVar3 = *(int *)(iVar5 + 4) + *(int *)(iVar5 + 8);
    if (uVar3 != 0) {
      if (uVar3 < 0xffffffe1) {
        uVar3 = uVar3 + 0x1f >> 5;
      }
      else {
        uVar3 = 0x8000000;
      }
      if (param_2 < uVar3) {
        return iVar6;
      }
    }
    iVar2 = FUN_0e074f30(*(undefined1 *)(local_24 + uVar4 * 0xc),*(undefined1 *)(iVar5 + 1));
    uVar4 = uVar4 + 1;
    if (iVar2 != 0) {
      iVar6 = iVar5;
    }
  } while( true );
}

