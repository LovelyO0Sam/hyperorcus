
void FUN_0e06ad60(void)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  byte bVar4;
  int iVar5;
  int iVar6;
  char *pcVar7;
  int iVar8;
  int iVar9;
  undefined4 uVar10;
  
  uVar10 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar10 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e08864a(DAT_0e06af1c,0);
  iVar8 = DAT_0e06af1c;
  iVar6 = 0;
  do {
    iVar5 = iVar6 * 0xc;
    iVar6 = iVar6 + 1;
    iVar9 = iVar8 + iVar5;
    *(undefined1 *)(iVar9 + 9) = 1;
    *(undefined1 *)(iVar9 + 10) = 0;
    *(undefined1 *)(iVar8 + iVar5) = 1;
  } while (iVar6 != 8);
  FUN_0e06ab28();
  FUN_0e07dc50(DAT_0e06af28,DAT_0e06af24,0x400,DAT_0e06af20,0,0,0,5,0);
  FUN_0e0859ec(DAT_0e06af28,DAT_0e06af2c);
  FUN_0e07e31c(DAT_0e06af28);
  uVar3 = DAT_0e06af38;
  pcVar7 = DAT_0e06af30;
  *DAT_0e06af34 = DAT_0e06af30;
  *DAT_0e06af3c = uVar3;
  if (pcVar7[5] != -1) {
    FUN_0e07aed8(uVar3,pcVar7 + 5);
  }
  iVar8 = DAT_0e06af44;
  *DAT_0e06af40 = DAT_0e06af44;
  *DAT_0e06af48 = uVar3;
  if (pcVar7[0xc] != -1) {
    FUN_0e07aed8(DAT_0e06af38,iVar8 + 5);
  }
  iVar8 = DAT_0e06af50;
  *DAT_0e06af4c = DAT_0e06af50;
  *DAT_0e06af54 = uVar3;
  if (pcVar7[0x13] != -1) {
    FUN_0e07aed8(DAT_0e06af38,iVar8 + 5);
  }
  iVar8 = DAT_0e06af5c;
  *DAT_0e06af58 = DAT_0e06af5c;
  *DAT_0e06af60 = uVar3;
  if (pcVar7[0x1a] != -1) {
    FUN_0e07aed8(DAT_0e06af38,iVar8 + 5);
  }
  iVar8 = DAT_0e06af68;
  *DAT_0e06af64 = DAT_0e06af68;
  *DAT_0e06af6c = uVar3;
  if (pcVar7[0x21] != -1) {
    FUN_0e07aed8(DAT_0e06af38,iVar8 + 5);
  }
  FUN_0e080306(DAT_0e06af70,1);
  iVar8 = DAT_0e06af78;
  *DAT_0e06af74 = DAT_0e06af78;
  *DAT_0e06af7c = uVar3;
  if (pcVar7[0x28] != -1) {
    FUN_0e07aed8(DAT_0e06af38,iVar8 + 5);
  }
  iVar8 = DAT_0e06af84;
  *DAT_0e06af80 = DAT_0e06af84;
  *DAT_0e06af88 = uVar3;
  if (pcVar7[0x2f] != -1) {
    FUN_0e07aed8(DAT_0e06af38,iVar8 + 5);
  }
  iVar8 = DAT_0e06af90;
  *DAT_0e06af8c = DAT_0e06af90;
  *DAT_0e06af94 = uVar3;
  if (pcVar7[0x36] != -1) {
    FUN_0e07aed8(DAT_0e06af38,iVar8 + 5);
  }
  iVar8 = DAT_0e06af9c;
  *DAT_0e06af98 = DAT_0e06af9c;
  *DAT_0e06afa0 = uVar3;
  if (pcVar7[0x3d] != -1) {
    FUN_0e07aed8(DAT_0e06af38,iVar8 + 5);
  }
  iVar8 = 0;
  pcVar7 = DAT_0e06af30;
  do {
    iVar5 = 0;
    iVar6 = DAT_0e06afa4;
    do {
      if ((*pcVar7 != '\0') && (*(char *)(iVar6 + 0x70) == *pcVar7)) {
        bVar4 = *(byte *)(DAT_0e06afa4 + iVar5 * 0x10 + 0x6f);
        if (pcVar7[6] == -2) {
          bVar4 = bVar4 | 0x80;
        }
        pcVar7[6] = bVar4;
        break;
      }
      iVar5 = iVar5 + 1;
      iVar6 = iVar6 + 0x10;
    } while (iVar5 != 8);
    iVar8 = iVar8 + 1;
    pcVar7 = pcVar7 + 7;
    if (iVar8 == 0xb) {
      FUN_0e080306(DAT_0e06afa8,0);
      FUN_0e080306(DAT_0e06afac);
      FUN_0e080306(DAT_0e06afb0);
      FUN_0e06c1d8();
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(uVar10);
      }
      InstructionSynchronizationBarrier(0xf);
      return;
    }
  } while( true );
}

