
void FUN_0e0b542c(undefined4 *param_1,undefined4 *param_2,uint param_3)

{
  short sVar1;
  bool bVar2;
  bool bVar3;
  int iVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  int iVar7;
  undefined4 uVar8;
  undefined4 *puVar9;
  undefined4 *puVar10;
  char local_39;
  undefined4 local_38 [7];
  uint local_1c;
  
  iVar4 = DAT_0e0b554c;
  bVar3 = false;
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setBasePriority(0);
  }
  InstructionSynchronizationBarrier(0xf);
  if (((param_3 & 0xff000000) == 0xff000000) && ((param_3 & 0xc) != 8)) {
    if (-1 < (int)(param_3 << 0x1c)) {
      bVar3 = true;
      param_2 = param_1;
    }
  }
  else {
    param_2 = (undefined4 *)0x0;
  }
  local_39 = '\0';
  switch(*(uint *)(DAT_0e0b554c + 4) & 0x1ff) {
  case 3:
    if (((-1 < *(int *)(DAT_0e0b554c + 0x2c) << 0x1e) && (-1 < *(int *)(DAT_0e0b554c + 0x2c))) &&
       (*(int *)(DAT_0e0b554c + 0x2c) << 1 < 0)) {
      iVar7 = param_2[6];
      *(uint *)(DAT_0e0b554c + 0x14) = *(uint *)(DAT_0e0b554c + 0x14) | 0x100;
      DataSynchronizationBarrier(0xf);
      InstructionSynchronizationBarrier(0xf);
      sVar1 = *(short *)(iVar7 + -2);
      *(uint *)(iVar4 + 0x14) = *(uint *)(iVar4 + 0x14) & 0xfffffeff;
      DataSynchronizationBarrier(0xf);
      InstructionSynchronizationBarrier(0xf);
      if (sVar1 == -0x20fe) {
        uVar8 = *param_2;
        break;
      }
      if ((*(uint *)(iVar4 + 0x28) & 0xff) != 0) {
        uVar8 = 1;
        goto LAB_0e0b5504;
      }
      if ((*(uint *)(iVar4 + 0x28) & 0xff00) != 0) {
        uVar8 = 1;
        goto LAB_0e0b551e;
      }
      if (0xffff < *(uint *)(iVar4 + 0x28)) goto switchD_0e0b546a_caseD_6;
    }
  default:
    uVar8 = 0;
    break;
  case 4:
    uVar8 = 0;
LAB_0e0b5504:
    uVar8 = FUN_0e0b53b4(uVar8,&local_39);
    break;
  case 5:
    uVar8 = 0;
LAB_0e0b551e:
    uVar8 = FUN_0e0b5348(uVar8,&local_39);
    break;
  case 6:
switchD_0e0b546a_caseD_6:
    uVar8 = FUN_0e0b52ec();
  }
  if (local_39 != '\0') {
    return;
  }
  puVar9 = local_38;
  puVar10 = param_2 + 8;
  do {
    uVar5 = *param_2;
    uVar6 = param_2[1];
    param_2 = param_2 + 2;
    *puVar9 = uVar5;
    puVar9[1] = uVar6;
    puVar9 = puVar9 + 2;
  } while (param_2 != puVar10);
  if (bVar3) {
    if ((local_1c & 0x1ff) == 0) {
      local_1c = ~(~(local_1c >> 9) << 9);
    }
  }
  else {
    local_1c = local_1c & 0xfffffe00;
  }
  FUN_0e0be59c(uVar8,local_38);
  return;
}

