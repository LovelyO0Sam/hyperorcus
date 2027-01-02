
void FUN_0e07d3a8(void)

{
  char cVar1;
  bool bVar2;
  uint uVar3;
  int iVar4;
  char *pcVar5;
  undefined4 uVar6;
  int iVar7;
  
  pcVar5 = DAT_0e07d3dc;
  iVar4 = DAT_0e07d3d8;
  do {
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      getBasePriority();
    }
    bVar2 = (bool)isCurrentModePrivileged();
    if ((bVar2) && (uVar3 = getBasePriority(), uVar3 == 0 || 0x60 < uVar3)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    uVar6 = FUN_0e085c78();
    cVar1 = *pcVar5;
    *(undefined4 *)(iVar4 + 0x14) = uVar6;
    if ((cVar1 == '\0') || (iVar7 = FUN_0e074d60(), iVar7 == 0)) {
      FUN_0e081312();
    }
  } while( true );
}

