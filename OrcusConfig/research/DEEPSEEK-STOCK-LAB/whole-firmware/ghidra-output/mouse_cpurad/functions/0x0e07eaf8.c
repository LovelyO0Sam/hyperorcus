
void FUN_0e07eaf8(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e07eb14 + 0xc) = DAT_0e07eb18 | *(uint *)(DAT_0e07eb14 + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

