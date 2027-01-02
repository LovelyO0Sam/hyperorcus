
void FUN_0e03c578(undefined1 *param_1,uint param_2,int param_3)

{
  byte bVar1;
  undefined1 uVar2;
  int iVar3;
  int *piVar4;
  int *piVar5;
  uint uVar6;
  int iVar7;
  undefined8 uVar8;
  undefined1 *local_20;
  uint local_1c;
  
  piVar5 = *(int **)(param_3 + 0x10);
  if ((2 < param_2) && (uVar6 = (uint)(byte)param_1[1], uVar6 < 4)) {
    local_20 = param_1;
    local_1c = param_2;
    switch(*param_1) {
    case 0:
      uVar2 = param_1[2];
      iVar7 = *piVar5;
      iVar3 = FUN_0e041a20(iVar7 + 0x14,uVar2,&local_20,1);
      piVar4 = (int *)FUN_0e041eae(piVar5,uVar6);
      if ((iVar3 != 0) && (piVar4 != (int *)0x0)) {
        FUN_0e041672(*(undefined4 *)(iVar7 + 0x30),uVar2);
        (**(code **)(*piVar4 + 0x10))(iVar3,local_20,*(undefined4 *)(*piVar4 + 0x18));
        FUN_0e0416b2(*(undefined4 *)(iVar7 + 0x30),uVar2,&local_1c);
        if (local_1c == 0) {
          FUN_0e041b12(piVar5,iVar3,1);
        }
      }
      break;
    case 1:
      FUN_0e041bdc(piVar5,param_1[2]);
      return;
    case 2:
      bVar1 = param_1[2];
      uVar8 = FUN_0e041a20(*piVar5 + 0x14,bVar1,&local_1c,1);
      if ((int)uVar8 != 0) {
        FUN_0e03f9dc(piVar5 + 0x11,(int)((ulonglong)uVar8 >> 0x20),0xffffffff,0xffffffff);
        *(ushort *)((int)piVar5 + uVar6 * 2 + 0xbc) = (ushort)bVar1;
        thunk_FUN_0e03facc(piVar5 + 0x11);
        FUN_0e042bf0(DAT_0e03c658,piVar5 + 0x16);
        return;
      }
      break;
    case 3:
      iVar3 = FUN_0e041bdc(piVar5,param_1[2]);
      if (-1 < iVar3) {
        FUN_0e041eae(piVar5,uVar6);
        return;
      }
    }
  }
  return;
}

