
void FUN_0e0b2920(void)

{
  short sVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  uint uVar5;
  uint uVar6;
  
  iVar2 = DAT_0e0b29bc;
  *(undefined1 *)(DAT_0e0b29bc + 0x32c) = 0x20;
  uVar5 = 0;
  *(undefined1 *)(iVar2 + 0x328) = 0;
  *(undefined1 *)(iVar2 + 0x4a3) = 0x40;
  *(undefined1 *)(iVar2 + 0x386) = 0x40;
  *(undefined1 *)(iVar2 + 0x325) = 0x60;
  *(undefined1 *)(iVar2 + 0x36d) = 0x80;
  *(undefined1 *)(iVar2 + 0x360) = 0xa0;
LAB_0e0b2954:
  do {
    while( true ) {
      sVar1 = (short)uVar5;
      uVar6 = uVar5;
      if (uVar5 != 0x60) break;
      uVar5 = 0x61;
    }
    while( true ) {
      uVar4 = (uint)sVar1;
      uVar5 = uVar6 + 1;
      if ((int)uVar4 < 0x61) break;
      if ((uVar4 == 0x86) || (uVar4 == 0x1a3)) goto LAB_0e0b2954;
      if (uVar4 != 0x6d) goto LAB_0e0b299c;
      if (uVar5 == 0x1d6) {
        return;
      }
      sVar1 = (short)uVar5;
      uVar6 = uVar5;
    }
    uVar3 = (uVar6 & 0xffff) - 0x25;
    if ((7 < (uVar3 & 0xffff)) || (-1 < (int)((0x89U >> (uVar3 & 0xff)) << 0x1f))) {
LAB_0e0b299c:
      *(int *)(iVar2 + ((uVar6 >> 5) + 0x20) * 4) = 1 << (uVar4 & 0x1f);
      DataSynchronizationBarrier(0xf);
      InstructionSynchronizationBarrier(0xf);
    }
    if (uVar5 == 0x1d6) {
      return;
    }
  } while( true );
}

