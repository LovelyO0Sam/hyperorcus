
int FUN_0e081e48(int param_1,int param_2)

{
  undefined4 uVar1;
  int iVar2;
  code *pcVar3;
  int *piVar4;
  int iVar5;
  undefined8 uVar6;
  
  uVar1 = FUN_0e08169e();
  if (*(char *)(param_1 + 0x3c) == '\0') {
LAB_0e081e5c:
    if (param_2 == 0) {
      *(undefined1 *)(param_1 + 0x3c) = 0;
    }
    else {
      uVar6 = FUN_0e081dee(param_1,uVar1,param_2);
      iVar5 = (int)uVar6;
      if (iVar5 == 0) goto LAB_0e081e9a;
      iVar2 = FUN_0e08226e(param_1,(int)((ulonglong)uVar6 >> 0x20),iVar5);
      if (iVar2 != 0) {
        return iVar2;
      }
      *(char *)(param_1 + 0x3c) = (char)param_2;
      for (piVar4 = *(int **)(iVar5 + 0xc); piVar4 != (int *)0x0; piVar4 = (int *)*piVar4) {
        pcVar3 = *(code **)(*(int *)(piVar4[1] + 8) + 0x20);
        if (pcVar3 != (code *)0x0) {
          (*pcVar3)();
        }
      }
    }
    iVar5 = 0;
  }
  else {
    iVar5 = FUN_0e081e16(param_1);
    if (iVar5 != 0) {
      iVar2 = FUN_0e08221a(param_1,iVar5);
      FUN_0e0886b6(param_1 + 0x3e,0,0x10);
      *(undefined1 *)(param_1 + 0x3c) = 0;
      for (piVar4 = *(int **)(iVar5 + 0xc); piVar4 != (int *)0x0; piVar4 = (int *)*piVar4) {
        pcVar3 = *(code **)(*(int *)(piVar4[1] + 8) + 0x24);
        if (pcVar3 != (code *)0x0) {
          (*pcVar3)();
        }
      }
      if (iVar2 != 0) {
        return iVar2;
      }
      goto LAB_0e081e5c;
    }
LAB_0e081e9a:
    iVar5 = -0x3d;
  }
  return iVar5;
}

