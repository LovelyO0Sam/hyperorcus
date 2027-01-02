
int FUN_0e082252(int param_1,uint param_2,undefined4 param_3)

{
  undefined1 uVar1;
  int iVar2;
  int iVar3;
  code *pcVar4;
  uint uVar5;
  undefined4 uVar6;
  
  uVar5 = param_2;
  uVar6 = param_3;
  iVar2 = FUN_0e081fe0();
  if ((iVar2 != 0) && (param_2 < 0x10)) {
    uVar1 = *(undefined1 *)(param_1 + param_2 + 0x3e);
    iVar3 = FUN_0e082116(param_1,iVar2,0,param_2,param_3,uVar5,uVar6);
    if (iVar3 == 0) {
      iVar3 = FUN_0e082116(param_1,iVar2,2,param_2,uVar1,uVar5,uVar6);
      if (iVar3 != 0) {
        return iVar3;
      }
      iVar3 = FUN_0e082116(param_1,iVar2,1,param_2,param_3,uVar5,uVar6);
      if (iVar3 != 0) {
        return iVar3;
      }
      pcVar4 = *(code **)(*(int *)(*(int *)(iVar2 + 4) + 8) + 4);
      if (pcVar4 != (code *)0x0) {
        (*pcVar4)(*(int *)(iVar2 + 4),param_2,param_3);
      }
      *(char *)(param_1 + param_2 + 0x3e) = (char)param_3;
      return 0;
    }
  }
  return -2;
}

