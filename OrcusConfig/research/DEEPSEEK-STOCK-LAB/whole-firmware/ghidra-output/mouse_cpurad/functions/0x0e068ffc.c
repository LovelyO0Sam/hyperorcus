
undefined4 FUN_0e068ffc(char param_1,char *param_2,uint param_3)

{
  undefined2 uVar1;
  undefined2 uVar2;
  char cVar3;
  char cVar4;
  char cVar5;
  bool bVar6;
  uint uVar7;
  undefined2 *puVar8;
  undefined4 uVar9;
  undefined4 uVar10;
  int iVar11;
  undefined4 *puVar12;
  undefined4 *puVar13;
  char *pcVar14;
  char *pcVar15;
  uint uVar16;
  undefined4 *puVar17;
  undefined4 *puVar18;
  undefined4 uVar19;
  undefined1 local_48 [2];
  undefined1 local_46 [2];
  undefined4 local_44 [2];
  undefined4 local_3c;
  
  if (((param_2 == (char *)0x0) || (param_3 < 0x22)) ||
     (uVar16 = (uint)(byte)(param_1 - 1), 2 < uVar16)) {
    uVar19 = 0;
  }
  else {
    uVar19 = 0;
    bVar6 = (bool)isCurrentModePrivileged();
    if (bVar6) {
      uVar19 = getBasePriority();
    }
    bVar6 = (bool)isCurrentModePrivileged();
    if ((bVar6) && (uVar7 = getBasePriority(), uVar7 == 0 || 0x60 < uVar7)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    puVar12 = local_44;
    puVar13 = (undefined4 *)(uVar16 * 0x1c + DAT_0e0690f8);
    puVar18 = puVar13 + 6;
    puVar17 = puVar12;
    do {
      uVar9 = *puVar13;
      uVar10 = puVar13[1];
      puVar13 = puVar13 + 2;
      *puVar17 = uVar9;
      puVar17[1] = uVar10;
      puVar17 = puVar17 + 2;
    } while (puVar13 != puVar18);
    *puVar17 = *puVar13;
    cVar5 = *(char *)(DAT_0e0690f8 + uVar16 * 0x1c);
    iVar11 = uVar16 * 0x1c + DAT_0e0690f8;
    cVar3 = *(char *)(iVar11 + 2);
    uVar1 = *(undefined2 *)(iVar11 + 4);
    cVar4 = *(char *)(iVar11 + 6);
    bVar6 = (bool)isCurrentModePrivileged();
    if (bVar6) {
      setBasePriority(uVar19);
    }
    InstructionSynchronizationBarrier(0xf);
    FUN_0e08864a(param_2 + 1,0,0x21);
    param_2[3] = (char)((ushort)uVar1 >> 8);
    *param_2 = param_1;
    param_2[1] = cVar5;
    param_2[2] = cVar3;
    param_2[4] = (char)uVar1;
    param_2[5] = cVar4;
    pcVar14 = param_2;
    do {
      uVar1 = *(undefined2 *)(puVar12 + 2);
      pcVar15 = pcVar14 + 4;
      pcVar14[7] = (char)uVar1;
      uVar2 = *(undefined2 *)((int)puVar12 + 10);
      pcVar14[6] = (char)((ushort)uVar1 >> 8);
      pcVar14[8] = (char)((ushort)uVar2 >> 8);
      pcVar14[9] = (char)uVar2;
      puVar12 = puVar12 + 1;
      pcVar14 = pcVar15;
    } while (pcVar15 != param_2 + 0x14);
    uVar1 = *DAT_0e0690fc;
    param_2[0x1b] = (char)uVar1;
    puVar8 = DAT_0e069100;
    param_2[0x1a] = (char)((ushort)uVar1 >> 8);
    uVar1 = *puVar8;
    param_2[0x1c] = (char)((ushort)uVar1 >> 8);
    param_2[0x1d] = (char)uVar1;
    FUN_0e068ab0(uVar16,local_48,local_46);
    uVar19 = 1;
    param_2[0x1f] = local_48[0];
    param_2[0x1e] = local_48[1];
    param_2[0x20] = local_46[1];
    param_2[0x21] = local_46[0];
  }
  return uVar19;
}

