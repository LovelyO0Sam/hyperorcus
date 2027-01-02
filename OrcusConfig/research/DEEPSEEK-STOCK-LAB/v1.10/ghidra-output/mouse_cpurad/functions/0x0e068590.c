
int FUN_0e068590(int *param_1,uint param_2)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  int iVar7;
  uint uVar8;
  uint local_30;
  int iStack_2c;
  
  iVar7 = *param_1;
  iVar5 = param_1[1];
  iVar1 = param_1[3];
  iVar3 = (**(code **)(*(int *)(iVar7 + 8) + 4))(iVar7,iVar5,&local_30);
  if (-1 < iVar3) {
    uVar8 = iStack_2c * 0x3e800 + (int)((ulonglong)local_30 * 0x3e800 >> 0x20);
    uVar4 = FUN_0e0682a8((int)((ulonglong)local_30 * 0x3e800),uVar8,DAT_0e068630,DAT_0e068634);
    uVar2 = DAT_0e068638;
    if ((DAT_0e068638 < uVar8) ||
       (uVar6 = param_2 * iStack_2c + (int)((ulonglong)param_2 * (ulonglong)local_30 >> 0x20),
       uVar8 = FUN_0e0682a8((int)((ulonglong)param_2 * (ulonglong)local_30),uVar6,DAT_0e068630,
                            DAT_0e068634), uVar2 < uVar6)) {
      iVar3 = -0x86;
    }
    else if (uVar4 < uVar8) {
      iVar3 = -0x16;
    }
    else {
      iVar3 = (*(code *)**(undefined4 **)(iVar7 + 8))(iVar7,iVar5,uVar4,uVar8,(short)iVar1);
    }
  }
  return iVar3;
}

