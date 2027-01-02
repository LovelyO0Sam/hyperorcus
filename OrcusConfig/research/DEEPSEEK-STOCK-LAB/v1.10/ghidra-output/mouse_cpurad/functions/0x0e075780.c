
void FUN_0e075780(void)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined4 *puVar4;
  int iVar5;
  undefined4 unaff_r4;
  undefined4 unaff_r5;
  undefined4 unaff_r6;
  undefined4 unaff_r7;
  undefined4 unaff_r8;
  undefined4 unaff_r9;
  undefined4 unaff_r10;
  undefined4 unaff_r11;
  undefined4 uVar6;
  
  iVar3 = DAT_0e0757dc;
  iVar5 = *(int *)(DAT_0e0757dc + 8);
  uVar6 = getProcessStackPointer();
  *(undefined4 *)(iVar5 + 0x30) = unaff_r4;
  *(undefined4 *)(iVar5 + 0x34) = unaff_r5;
  *(undefined4 *)(iVar5 + 0x38) = unaff_r6;
  *(undefined4 *)(iVar5 + 0x3c) = unaff_r7;
  *(undefined4 *)(iVar5 + 0x40) = unaff_r8;
  *(undefined4 *)(iVar5 + 0x44) = unaff_r9;
  *(undefined4 *)(iVar5 + 0x48) = unaff_r10;
  *(undefined4 *)(iVar5 + 0x4c) = unaff_r11;
  *(undefined4 *)(iVar5 + 0x50) = uVar6;
  puVar4 = DAT_0e0757e0;
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  iVar5 = *(int *)(iVar3 + 0x18);
  *(int *)(iVar3 + 8) = iVar5;
  *puVar4 = 0x8000000;
  *DAT_0e0757e4 = *(undefined4 *)(iVar5 + 0x80);
  uVar6 = *(undefined4 *)(iVar5 + 0x84);
  *(undefined4 *)(iVar5 + 0x84) = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar6);
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setProcessStackPointer(*(undefined4 *)(iVar5 + 0x50));
  }
  FUN_0e081368(iVar5);
  return;
}

