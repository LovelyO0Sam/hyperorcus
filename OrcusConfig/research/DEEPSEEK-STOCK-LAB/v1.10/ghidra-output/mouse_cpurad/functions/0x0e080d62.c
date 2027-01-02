
int FUN_0e080d62(int param_1)

{
  char cVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  undefined4 extraout_r1;
  code *pcVar5;
  
  iVar4 = *(int *)(param_1 + 0x10);
  iVar2 = *(int *)(param_1 + 4);
  if (*(char *)(iVar2 + 0x10) != '\x01') {
    FUN_0e0811ac(*(undefined4 *)(iVar4 + 4),0);
  }
  FUN_0e080d9a(iVar2);
  cVar1 = FUN_0e080d8a(iVar4 + 0x3c,0);
  if (cVar1 == '\0') {
LAB_0e080dd6:
    iVar2 = 0;
  }
  else {
    pcVar5 = *(code **)(*(int *)(*(int *)(iVar2 + 8) + 8) + 0x10);
    if (pcVar5 != (code *)0x0) {
      iVar3 = (*pcVar5)(*(int *)(iVar2 + 8),*(undefined4 *)(iVar2 + 0xc),extraout_r1);
      if (iVar3 != 0) {
        return iVar3;
      }
      pcVar5 = *(code **)(*(int *)(*(int *)(iVar2 + 8) + 8) + 4);
      if (pcVar5 != (code *)0x0) {
        iVar2 = (*pcVar5)(*(int *)(iVar2 + 8),*(undefined4 *)(iVar2 + 0xc),0);
        if (iVar2 != 0) {
          return iVar2;
        }
        FUN_0e0859e0(iVar4 + 0x28);
        goto LAB_0e080dd6;
      }
    }
    iVar2 = -0x58;
  }
  return iVar2;
}

