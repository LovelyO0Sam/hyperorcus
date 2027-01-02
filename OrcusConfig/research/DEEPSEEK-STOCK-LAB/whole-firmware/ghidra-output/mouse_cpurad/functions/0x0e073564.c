
void FUN_0e073564(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e073580 + 0xc) = DAT_0e073584 | *(uint *)(DAT_0e073580 + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

