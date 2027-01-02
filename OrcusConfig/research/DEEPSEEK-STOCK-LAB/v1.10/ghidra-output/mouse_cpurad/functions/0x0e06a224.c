
void FUN_0e06a224(void)

{
  code *pcVar1;
  int iVar2;
  uint uVar3;
  undefined4 in_r3;
  int iVar4;
  int iVar5;
  int *piVar6;
  
  pcVar1 = DAT_0e06a34c;
  iVar5 = *DAT_0e06a348;
  piVar6 = (int *)*DAT_0e06a350;
  *(undefined4 *)(*piVar6 + (*(byte *)(iVar5 + 5) + 0x40) * 4) = 0;
  iVar4 = *piVar6 + (uint)*(byte *)(iVar5 + 5) * 4;
  uVar3 = *(uint *)(iVar4 + 0x510) & 0xfffcffff;
  *(uint *)(iVar4 + 0x510) = uVar3;
  iVar4 = FUN_0e069b00(*(undefined1 *)(iVar5 + 1),*(undefined1 *)(iVar5 + 2),uVar3,iVar4,in_r3);
  iVar2 = (*pcVar1)(*(undefined1 *)(iVar5 + 6),iVar4);
  if (iVar2 == 1) {
    *(int *)(*piVar6 + 0x358) = 1 << *(sbyte *)(iVar5 + 5);
    return;
  }
  switch(iVar2) {
  case 2:
    iVar4 = *piVar6 + (uint)*(byte *)(iVar5 + 5) * 4;
    uVar3 = *(uint *)(iVar4 + 0x510) | 0x30000;
    goto LAB_0e06a2ac;
  case 3:
    if (iVar4 == 0) goto switchD_0e06a276_caseD_5;
    (*pcVar1)(*(undefined1 *)(iVar5 + 6),1);
    break;
  case 4:
    iVar4 = *piVar6 + (uint)*(byte *)(iVar5 + 5) * 4;
    uVar3 = *(uint *)(iVar4 + 0x510) | 0x20000;
    *(uint *)(iVar4 + 0x510) = uVar3;
    iVar4 = FUN_0e069b00(*(undefined1 *)(iVar5 + 1),*(undefined1 *)(iVar5 + 2),uVar3,iVar4,in_r3);
    if (iVar4 == 0) {
      iVar4 = (*DAT_0e06a354)(*(undefined1 *)(iVar5 + 6),0);
      if (iVar4 != 0) {
        if (iVar4 == 1) {
          iVar4 = *piVar6 + (uint)*(byte *)(iVar5 + 5) * 4;
          *(uint *)(iVar4 + 0x510) = *(uint *)(iVar4 + 0x510) & 0xfffcffff;
          return;
        }
        if (iVar4 == 5) {
          *(int *)(*piVar6 + 0x354) = 1 << *(sbyte *)(iVar5 + 5);
          *(undefined4 *)(*piVar6 + (*(byte *)(iVar5 + 5) + 0x40) * 4) = 0;
          return;
        }
        return;
      }
      iVar4 = *piVar6 + (uint)*(byte *)(iVar5 + 5) * 4;
      *(uint *)(iVar4 + 0x510) = *(uint *)(iVar4 + 0x510) & 0xfffcffff;
      goto switchD_0e06a276_caseD_5;
    }
    break;
  case 5:
switchD_0e06a276_caseD_5:
    iVar4 = *piVar6 + (uint)*(byte *)(iVar5 + 5) * 4;
    uVar3 = *(uint *)(iVar4 + 0x510) | 0x10000;
    goto LAB_0e06a2ac;
  case 6:
    break;
  default:
    goto switchD_0e06a276_default;
  }
  iVar4 = *piVar6 + (uint)*(byte *)(iVar5 + 5) * 4;
  uVar3 = *(uint *)(iVar4 + 0x510) | 0x20000;
LAB_0e06a2ac:
  *(uint *)(iVar4 + 0x510) = uVar3;
  *(int *)(*piVar6 + 0x354) = 1 << *(sbyte *)(iVar5 + 5);
switchD_0e06a276_default:
  return;
}

